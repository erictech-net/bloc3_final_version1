"""Parcours de réservation côté client : réserver, payer (fictif), annuler,
consulter et télécharger un billet PDF avec QR code.

Les règles métier restent dans PostgreSQL. Le paiement est simulé : aucune
donnée bancaire n'est saisie et aucun prestataire n'est appelé.

Dépendances : streamlit, supabase, reportlab, qrcode[pil]
"""
import streamlit as st
import logging
from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo

import qrcode
"""
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
"""
from supabase_client import get_context

logger = logging.getLogger(__name__)

NB_PLACES_MIN = 1
NB_PLACES_MAX = 40
FUSEAU_AFFICHAGE = ZoneInfo("Europe/Paris")


def _message_erreur(exc):
    """Retourne le message de l'erreur PostgREST, ou le texte de l'exception."""
    return str(getattr(exc, "message", None) or exc)


def _formater_date(date_iso):
    """Convertit la date UTC renvoyée par Supabase en heure locale lisible."""
    dt = datetime.fromisoformat(str(date_iso).replace("Z", "+00:00"))
    return dt.astimezone(FUSEAU_AFFICHAGE).strftime("%d/%m/%Y à %H h %M")


def _generer_pdf(billet):
    """Construit un PDF A5 avec les informations du billet et un QR code.

    billet : ligne renvoyée par la fonction SQL billet_reservation.
    Retourne les octets du fichier PDF.
    """
    contenu_qr = f"CINEMA|{billet['reservation_id']}|{billet['code_billet']}"

    # QR code généré en mémoire (PNG), sans fichier temporaire
    image_qr = qrcode.make(contenu_qr)
    tampon_qr = BytesIO()
    image_qr.save(tampon_qr, format="PNG")
    tampon_qr.seek(0)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A5)
    largeur, hauteur = A5

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(15 * mm, hauteur - 22 * mm, "Billet de cinéma")

    lignes = [
        ("Film", billet["titre"]),
        ("Séance", _formater_date(billet["date_seance"])),
        ("Salle", billet["salle"]),
        ("Places", str(billet["nb_places"])),
        ("Total", f"{float(billet['total_price']):.2f} €"),
        ("Au nom de", billet.get("client_name") or "—"),
        ("Code billet", billet["code_billet"]),
    ]

    pdf.setFont("Helvetica", 11)
    y = hauteur - 40 * mm
    for libelle, valeur in lignes:
        pdf.drawString(15 * mm, y, f"{libelle} : {valeur}")
        y -= 9 * mm

    pdf.drawImage(
        ImageReader(tampon_qr),
        largeur - 65 * mm,
        22 * mm,
        width=50 * mm,
        height=50 * mm,
    )

    pdf.setFont("Helvetica-Oblique", 8)
    pdf.drawString(
        15 * mm,
        12 * mm,
        "Paiement fictif (simulation) : aucun encaissement réel.",
    )

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()


def seances_disponibles(film_id):
    """Liste les séances futures d'un film avec les places restantes."""
    context = get_context()
    if context is None:
        return []

    client, _, _ = context
    try:
        result = client.rpc("seances_disponibles", {"p_film_id": film_id}).execute()
        return result.data or []
    except Exception as exc:
        logger.warning(
            "Echec lecture des séances du film %s : %s",
            film_id,
            _message_erreur(exc),
        )
        return []


def reserver(seance_id, nb_places):
    """Réserve des places. Retourne (succes, message, reservation_id).

    Le prix est calculé par la fonction SQL reserver_places, jamais à partir
    d'une valeur envoyée par le navigateur.
    """
    if not isinstance(nb_places, int) or isinstance(nb_places, bool):
        return False, "Le nombre de places doit être un entier.", None

    if not NB_PLACES_MIN <= nb_places <= NB_PLACES_MAX:
        return False, f"Choisis entre {NB_PLACES_MIN} et {NB_PLACES_MAX} places.", None

    context = get_context()
    if context is None:
        return False, "Connecte-toi pour réserver.", None

    client, _, _ = context
    try:
        result = client.rpc(
            "reserver_places",
            {"p_seance_id": seance_id, "p_nb": nb_places},
        ).execute()
    except Exception as exc:
        message = _message_erreur(exc)
        logger.warning("Echec réservation séance %s : %s", seance_id, message)

        if "complète" in message:
            return (
                False,
                "Cette séance est complète, ou il ne reste pas assez de places.",
                None,
            )
        if "passée" in message:
            return False, "Cette séance est déjà passée.", None
        if "Non authentifié" in message:
            return False, "Ta session a expiré. Reconnecte-toi.", None
        return False, "Réservation impossible pour le moment.", None

    return True, "Réservation enregistrée. Procède au paiement.", result.data


def payer_fictif(reservation_id):
    """Simule un paiement réussi. Retourne (succes, message).

    Aucun encaissement réel : la fonction SQL passe le statut à « paye »
    et génère le code du billet.
    """
    context = get_context()
    if context is None:
        return False, "Connecte-toi pour payer."

    client, _, _ = context
    try:
        client.rpc(
            "payer_reservation_fictif",
            {"p_reservation_id": reservation_id},
        ).execute()
    except Exception as exc:
        message = _message_erreur(exc)
        logger.warning("Echec paiement fictif %s : %s", reservation_id, message)

        if "introuvable" in message or "non payable" in message:
            return False, "Cette réservation ne peut pas être payée."
        return False, "Paiement impossible pour le moment."

    return True, "Paiement simulé avec succès. Ton billet est disponible."


def annuler(reservation_id):
    """Annule une réservation. Retourne (succes, message).

    La règle de délai (24 h) est vérifiée dans la fonction SQL annuler_reservation.
    """
    context = get_context()
    if context is None:
        return False, "Connecte-toi pour annuler."

    client, _, _ = context
    try:
        client.rpc(
            "annuler_reservation",
            {"p_reservation_id": reservation_id},
        ).execute()
    except Exception as exc:
        message = _message_erreur(exc)
        logger.warning("Echec annulation %s : %s", reservation_id, message)

        if "24 h" in message:
            return False, "Annulation impossible moins de 24 h avant la séance."
        if "introuvable" in message:
            return False, "Réservation introuvable."
        return False, "Annulation impossible pour le moment."

    return True, "Réservation annulée."

def mes_reservations():
    """Liste les réservations de l'utilisateur connecté.

    La RLS ne renvoie que les lignes de cet utilisateur. Le filtre client_id
    est une précaution supplémentaire, pas la protection principale.
    """
    context = get_context()
    if context is None:
        return []

    client, user, _ = context

    try:
        result = (
            client.table("reservations")
            .select(
                "id,seance_id,nb_places,total_price,"
                "status,payment_status,created_at"
            )
            .eq("client_id", user.id)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []
    except Exception as exc:
        logger.warning(
            "Échec lecture des réservations : %s",
            _message_erreur(exc),
        )
        return []
        
def telecharger_billet(reservation_id):
    """Génère le billet PDF d'une réservation payée. Retourne (succes, message, pdf_bytes).

    La fonction SQL billet_reservation ne renvoie une ligne que si la réservation
    appartient à l'utilisateur connecté, est confirmée et payée.
    """
    context = get_context()
    if context is None:
        return False, "Connecte-toi pour obtenir ton billet.", None

    client, _, _ = context
    try:
        result = client.rpc(
            "billet_reservation",
            {"p_reservation_id": reservation_id},
        ).execute()
        lignes = result.data or []
    except Exception as exc:
        logger.warning("Echec lecture du billet %s : %s", reservation_id, _message_erreur(exc))
        return False, "Billet indisponible pour le moment.", None

    if not lignes:
        return False, "Billet indisponible : la réservation doit être confirmée et payée.", None

    try:
        pdf_bytes = _generer_pdf(lignes[0])
    except Exception as exc:
        logger.warning("Echec génération PDF %s : %s", reservation_id, exc)
        return False, "Génération du billet impossible.", None

    return True, "Billet prêt.", pdf_bytes
             st.write(film.get("description") or "Résumé à venir.")
                    st.write(f"⭐ Note : {film.get('note', 0)}/10")
