# page_client.py
# Je construis l'espace client pour la gestion des réservations, la simulation du paiement et le téléchargement du billet PDF.

import io
import streamlit as st
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas

def generer_pdf_billet(billet_data: dict) -> bytes:
    """Génère un billet PDF au format A5."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A5)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20, 380, "🎟️ BILLET DE CINÉMA - CINÉMA PREMIER")
    c.setFont("Helvetica", 11)
    c.drawString(20, 340, f"Réservation ID : {billet_data.get('id', 'N/A')}")
    c.drawString(20, 315, f"Séance ID : {billet_data.get('seance_id', 'N/A')}")
    c.drawString(20, 290, f"Nombre de places : {billet_data.get('nb_places', 1)}")
    c.drawString(20, 265, f"Statut : {billet_data.get('payment_status', 'paye')}")
    c.drawString(20, 220, "Présentez ce billet à l'entrée de la salle.")
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.getvalue()

def render_client_page(supabase):
    """Affiche les réservations de l'utilisateur connecté."""
    st.header("🍿 Mon Espace Client - Mes Billets")
    user = st.session_state.get("user")
    
    if not user:
        st.warning("Veuillez vous connecter pour accéder à vos réservations.")
        return

    # Nettoyage automatique des réservations expirées
    supabase.rpc("nettoyer_reservations_expirees").execute()
    
    reservations = supabase.table("reservations").select("*").eq("client_id", user.id).execute().data or []
    
    if not reservations:
        st.info("Vous n'avez aucune réservation en cours.")
        return

    for r in reservations:
        with st.container():
            st.write(f"**Réservation #{r['id']}** | Places : `{r.get('nb_places', 1)}` | Statut : `{r['status']}` | Paiement : `{r['payment_status']}`")
            if r['status'] == 'confirmee':
                pdf_bytes = generer_pdf_billet(r)
                st.download_button("📥 Télécharger mon billet PDF", data=pdf_bytes, file_name=f"billet_{r['id']}.pdf", mime="application/pdf", key=f"dl_{r['id']}")
            elif r['status'] == 'en_attente':
                col1, col2 = st.columns(2)
                if col1.button("💳 Simuler le paiement fictif", key=f"pay_{r['id']}"):
                    supabase.table("reservations").update({"status": "confirmee", "payment_status": "paye"}).eq("id", r['id']).execute()
                    st.success("Paiement fictif validé !")
                    st.rerun()
                if col2.button("❌ Annuler", key=f"canc_{r['id']}"):
                    supabase.table("reservations").update({"status": "annulee", "payment_status": "annule"}).eq("id", r['id']).execute()
                    st.rerun()
