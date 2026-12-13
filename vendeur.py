# vendeur.py
# Je construis l'espace vendeur pour la saisie manuelle des séances, la gestion des films et l'importation JSON du catalogue.
import io
import streamlit as st
from PIL import Image
import json
from datetime import datetime, timedelta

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

# gestion des affiches films

def optimiser_et_uploader_poster(supabase_client, uploaded_file, film_id: str) -> str:
    """
    Redimensionne l'image en miniature WebP (300x450) et l'envoie sur Supabase Storage.
    Seuls le vendeur et l'admin peuvent exécuter cette action.
    """
    # 1. Redimensionnement et compression en WebP (Pillow)
    img = Image.open(uploaded_file)
    img.thumbnail((300, 450))  # Format miniature optimisé
    
    buffer = io.BytesIO()
    img.save(buffer, format="WEBP", quality=80)
    buffer.seek(0)
    
    file_path = f"film_{film_id}.webp"
    
    # 2. Upload dans le bucket Supabase Storage
    supabase_client.storage.from_("posters").upload(
        file_path, 
        buffer.getvalue(), 
        file_options={"content-type": "image/webp", "upsert": "true"}
    )
    
    
    # 3. Récupération de l'URL publique générée
    public_url = supabase_client.storage.from_("posters").get_public_url(file_path)
    return public_url
    
def afficher_formulaire_programmation_seance(supabase):
    st.subheader("🗓️ Programmer une nouvelle séance")

    # 1. Récupération de tous les films enregistrés dans Supabase
    try:
        res_films = supabase.table("films").select("id, titre, genre").execute()
        liste_films = res_films.data or []
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des films : {str(e)}")
        return

    if not liste_films:
        st.warning("⚠️ Aucun film n'est disponible dans la base. Veuillez d'abord ajouter un film.")
        return

    # 2. Dictionnaire de correspondance : Nom lisible ➔ UUID Supabase
    dict_films = {
        f"{film['titre']} ({film.get('genre', 'N/A')})": film["id"] 
        for film in liste_films
    }

    # 3. Menu déroulant pour le vendeur
    titre_choisi = st.selectbox(
        "🎬 Sélectionnez le film à programmer :",
        options=list(dict_films.keys())
    )

    # L'ID exact du film sélectionné est récupéré instantanément
    film_id_selectionne = dict_films[titre_choisi]

    st.caption(f"🔑 ID système du film sélectionné : `{film_id_selectionne}`")

    # 4. Formulaire pour la date, l'heure et la salle...
    with st.form("form_nouvelle_seance"):
        date_heure = st.datetime_input("Date et heure de la séance")
        prix = st.number_input("Prix de la place (€)", min_value=5.0, max_value=25.0, value=10.0)
        
        btn_submit = st.form_submit_button("➕ Valider la séance")
        
        if btn_submit:
            try:
                # Création de la séance avec l'ID récupéré automatiquement
                supabase.table("seances").insert({
                    "film_id": film_id_selectionne,
                    "date_heure": date_heure.isoformat(),
                    "prix": prix
                }).execute()
                st.success(f"✅ Séance pour **{titre_choisi}** programmée avec succès !")
            except Exception as err:
                st.error(f"Erreur lors de la création : {str(err)}")
