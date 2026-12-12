# vendeur.py
# Je construis l'espace vendeur pour la saisie manuelle des séances, la gestion des films et l'importation JSON du catalogue.

import json
from datetime import datetime, timedelta
import streamlit as st

def render_vendeur_page(supabase):
    """Interface vendeur : programmation de séances et import JSON."""
    st.header("🎟️ Espace Vendeur - Programmation & Catalogue")
    user = st.session_state.get("user")
    vendor_id = user.id if user else None

    tab1, tab2 = st.tabs(["➕ Programmer une séance", "📁 Importer catalogue (JSON)"])

    with tab1:
        with st.form("form_seance_vendeur"):
            film_id = st.text_input("ID du Film")
            salle_id = st.text_input("ID de la Salle", value="salle_1")
            date_s = st.date_input("Date de la séance")
            heure_s = st.time_input("Heure de la séance")
            duree = st.number_input("Durée du film (minutes)", min_value=65, value=120)
            
            if st.form_submit_button("Publier la séance"):
                debut = datetime.combine(date_s, heure_s)
                fin = debut + timedelta(minutes=duree)
                
                # Contrôles métiers : 65 min minimum, créneau 10h-19h
                if duree < 65:
                    st.error("Le film doit durer au moins 65 minutes.")
                elif debut.hour < 10 or fin.hour > 19 or (fin.hour == 19 and fin.minute > 0):
                    st.error("La séance doit se dérouler entre 10h00 et 19h00.")
                else:
                    supabase.table("seances").insert({
                        "film_id": film_id,
                        "salle_id": salle_id,
                        "date_heure": debut.isoformat(),
                        "duree_minutes": duree
                    }).execute()
                    st.success("Séance enregistrée avec succès !")

    with tab2:
        st.subheader("Importation massive de films via JSON")
        file_json = st.file_uploader("Choisissez votre fichier films.json", type=["json"])
        if file_json:
            try:
                data = json.load(file_json)
                st.info(f"{len(data)} films détectés.")
                if st.button("🚀 Valider l'importation"):
                    for film in data:
                        film["vendeur_id"] = vendor_id
                        supabase.table("films").insert(film).execute()
                    st.success("Catalogue importé avec succès !")
                    st.rerun()
            except Exception as e:
                st.error(f"Erreur d'importation : {str(e)}")
