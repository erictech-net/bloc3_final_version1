#Ici je gère l'espace_client
# Module de gestion de l'Espace Client.
# Gère :
# 1. L'affichage des réservations actives (en attente ou confirmées).
# 2. Le nettoyage automatique des réservations temporaires de plus de 10 minutes.
# 3. La simulation du paiement fictif en 1 clic pour valider la réservation.

from datetime import datetime, timedelta
import streamlit as st


def _nettoyer_et_charger_reservations(supabase, user_id: str):
    """
    Exécute le nettoyage des réservations expirées (10 min) 
    puis récupère la liste à jour des réservations de l'utilisateur.
    """
    try:
        # 1. Nettoyage automatique des réservations non payées après 10 minutes
        supabase.rpc("nettoyer_reservations_expirees").execute()

        # 2. Récupération des réservations de l'utilisateur avec jointure sur les séances
        res = (
            supabase.table("reservations")
            .select("id, nb_places, status, payment_status, created_at, seances(id, date_heure, prix, films(titre, genre))")
            .eq("client_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )
        return res.data or []
    except Exception as e:
        st.error(f"Erreur lors du chargement de vos réservations : {str(e)}")
        return []


def render_client_page(supabase):
    """
    Interface principale de l'Espace Client.
    """
    st.title("🎟️ Mon Espace Client — Mes Réservations")

    user = st.session_state.get("user")
    if not user:
        st.warning("🔒 Veuillez vous connecter pour accéder à vos réservations.")
        return

    # Chargement à jour
    reservations = _nettoyer_et_charger_reservations(supabase, user.id)

    if not reservations:
        st.info("Vous n'avez aucune réservation en cours.")
        return

    st.markdown("##### 📜 Historique & Billets en cours")

    # Séparation entre réservations en attente et réservations confirmées
    en_attente = [r for r in reservations if r["status"] == "en_attente"]
    confirmees = [r for r in reservations if r["status"] == "confirmee"]

    # 1. SECTION : RÉSERVATIONS EN ATTENTE DE PAIEMENT (10 MIN MAX)
    if en_attente:
        st.subheader("⏳ Réservations temporaires (À régler sous 10 min ⏰ )")

        for res in en_attente:
            seance = res.get("seances") or {}
            film = seance.get("films") or {}

            # Calcul du temps restant avant expiration
            creation_str = res.get("created_at")
            if creation_str:
                creation_dt = datetime.fromisoformat(creation_str.replace("Z", "+00:00")).replace(tzinfo=None)
                expiration_dt = creation_dt + timedelta(minutes=10)
                temps_restant = expiration_dt - datetime.utcnow()
                minutes_restantes = max(0, int(temps_restant.total_seconds() // 60))
            else:
                minutes_restantes = 10

            with st.container(border=True):
                col_info, col_pay = st.columns([2, 1])

                with col_info:
                    st.markdown(f"### 🎬 {film.get('titre', 'Film')}")
                    st.write(f"📅 **Séance :** {seance.get('date_heure', 'N/A')}")
                    st.write(f"🎟️ **Places :** {res.get('nb_places', 1)} place(s)")
                    st.write(f"💶 **Montant total :** {res.get('nb_places', 1) * seance.get('prix', 10.0):.2f} €")
                    st.caption(f"⏱️ **Temps restant avant annulation :** {minutes_restantes} minute(s)")

                with col_pay:
                    st.markdown("##### 💳 Règlement")
                    if st.button("💳 Simuler le paiement fictif", key=f"btn_pay_{res['id']}", use_container_width=True, type="primary"):
                        try:
                            # Validation du paiement fictif
                            supabase.table("reservations").update({
                                "status": "confirmee",
                                "payment_status": "paye"
                            }).eq("id", res["id"]).execute()

                            st.success("✅ Paiement fictif réussi ! Votre billet est validé.")
                            st.rerun()
                        except Exception as err:
                            st.error(f"❌ Échec du règlement : {str(err)}")

    # 2. SECTION : BILLETS CONFIRMÉS ET VALIDES
    if confirmees:
        st.subheader("✅ Mes Billets Confirmés")

        for res in confirmees:
            seance = res.get("seances") or {}
            film = seance.get("films") or {}

            with st.container(border=True):
                col_txt, col_qr = st.columns([3, 1])
                with col_txt:
                    st.markdown(f"### 🎬 {film.get('titre', 'Film')}")
                    st.write(f"🎟️ **Billet n° :** `{res['id']}`")
                    st.write(f"📅 **Séance :** {seance.get('date_heure', 'N/A')}")
                    st.write(f"👤 **Nombre de places :** {res.get('nb_places', 1)}")
                    st.success("STATUS : Payé / Confirmé")

                with col_qr:
                    st.info("🎟️ **Billet Valide**\nPrésentez votre identifiant à l'entrée.")
