# vendeur.py
# Je construis l'espace vendeur pour la saisie manuelle des séances, la gestion des films et l'importation JSON du catalogue.
import io
import streamlit as st
from PIL import Image
import json
from datetime import datetime, timedelta

# vendeur.py
# Module d'administration pour les Vendeurs et Administrateurs.
# Gère :
# 1. La programmation des séances avec validation des règles métiers (10h-19h, durée >= 65m, pause 15m).
# 2. La sélection ergonomique des films et des salles via menus déroulants (titres/noms ➔ UUID).
# 3. La gestion et la compression des affiches (WebP 300x450) vers Supabase Storage.
# 4. L'importation groupée de catalogue via fichier JSON.

# *******************************************************
# HELPER STORAGE : Compression et Upload d'Affiches
# ====================================================================
def uploader_et_associer_affiche(supabase, uploaded_file, film_id: str) -> str:
    """
    Redimensionne l'image au format 300x450 (WebP), l'envoie sur le bucket 
    'posters' de Supabase Storage et met à jour la colonne poster_url du film.
    """
    try:
        # Ouverture et conversion RGB
        image = Image.open(uploaded_file)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # Redimensionnement optimisé 2:3
        image.thumbnail((300, 450))

        # Compression WebP en mémoire RAM
        buffer = io.BytesIO()
        image.save(buffer, format="WEBP", quality=82)
        buffer_data = buffer.getvalue()

        file_name = f"poster_{film_id}.webp"

        # Upload vers Supabase Storage
        supabase.storage.from_("posters").upload(
            file_name,
            buffer_data,
            file_options={"content-type": "image/webp", "upsert": "true"}
        )

        # Récupération de l'URL publique
        public_url = supabase.storage.from_("posters").get_public_url(file_name)

        # Mise à jour SQL
        supabase.table("films").update({"poster_url": public_url}).eq("id", film_id).execute()

        # Invalidation du cache catalogue
        st.cache_data.clear()
        return public_url

    except Exception as e:
        raise RuntimeError(f"Erreur lors du traitement de l'affiche : {str(e)}")


# *************************************************************
# ONGLET 1 : Programmation des Séances
# ====================================================================
def _afficher_onglet_programmation(supabase):
    st.subheader("🗓️ Programmer une nouvelle séance")

    # 1. Récupération des films
    try:
        res_films = supabase.table("films").select("id, titre, genre").execute()
        liste_films = res_films.data or []
    except Exception as e:
        st.error(f"Erreur lors du chargement des films : {str(e)}")
        return

    # 2. Récupération des salles actives
    try:
        res_salles = (
            supabase.table("salles")
            .select("id, nom, capacite")
            .eq("active", True)
            .execute()
        )
        liste_salles = res_salles.data or []
    except Exception as e:
        st.error(f"Erreur lors du chargement des salles : {str(e)}")
        return

    if not liste_films:
        st.warning("⚠️ Aucun film disponible. Ajoutez d'abord un film dans la base.")
        return

    if not liste_salles:
        st.warning("⚠️ Aucune salle active configurée dans la base.")
        return

    # Dictionnaires de correspondance (Label lisible ➔ UUID Supabase)
    dict_films = {f"{f['titre']} ({f.get('genre', 'N/A')})": f["id"] for f in liste_films}
    dict_salles = {f"{s['nom']} (Capacité : {s['capacite']} places)": s["id"] for s in liste_salles}

    # Sélecteurs ergonomiques
    col_film, col_salle = st.columns(2)
    with col_film:
        titre_choisi = st.selectbox("🎬 Sélectionner le Film", options=list(dict_films.keys()))
        film_id = dict_films[titre_choisi]

    with col_salle:
        salle_choisie = st.selectbox("🏛️ Sélectionner la Salle", options=list(dict_salles.keys()))
        salle_id = dict_salles[salle_choisie]

    col_date, col_heure, col_duree = st.columns(3)
    with col_date:
        date_seance = st.date_input("📅 Date de projection")

    with col_heure:
        heure_seance = st.time_input("⏰ Heure de début", value=datetime.strptime("10:00", "%H:%M").time())

    with col_duree:
        duree_minutes = st.number_input("⏱️ Durée (min)", min_value=65, value=120, step=5)

    prix = st.number_input("💶 Prix de la place (€)", min_value=5.0, max_value=30.0, value=10.0, step=0.5)

    dh_debut = datetime.combine(date_seance, heure_seance)
    dh_fin = dh_debut + timedelta(minutes=duree_minutes)

    if st.button("➕ Valider et enregistrer la séance", use_container_width=True, type="primary"):
        # RÈGLE 1 : Plage horaire 10h00 -> 19h00
        if heure_seance.hour < 10 or (heure_seance.hour >= 19 and heure_seance.minute > 0):
            st.error("❌ La séance doit obligatoirement démarrer entre 10h00 et 19h00.")
            return

        # RÈGLE 2 : Vérification du chevauchement + Pause obligatoire 15 minutes
        try:
            debut_jour = datetime.combine(date_seance, datetime.min.time()).isoformat()
            fin_jour = datetime.combine(date_seance, datetime.max.time()).isoformat()

            seances_existantes = (
                supabase.table("seances")
                .select("date_heure, duree_minutes")
                .eq("salle_id", salle_id)
                .gte("date_heure", debut_jour)
                .lte("date_heure", fin_jour)
                .execute()
                .data or []
            )

            conflit = False
            for s in seances_existantes:
                s_debut = datetime.fromisoformat(s["date_heure"]).replace(tzinfo=None)
                s_fin = s_debut + timedelta(minutes=s["duree_minutes"])

                # Intervalles étendus avec les 15 minutes de nettoyage
                s_fin_marge = s_fin + timedelta(minutes=15)
                dh_fin_marge = dh_fin + timedelta(minutes=15)

                if (dh_debut < s_fin_marge) and (dh_fin_marge > s_debut):
                    conflit = True
                    break

            if conflit:
                st.error("❌ Conflit horaire ! La salle est déjà réservée sur ce créneau (en incluant la pause obligatoire de 15 min).")
                return

            # Insertion en base SQL
            supabase.table("seances").insert({
                "film_id": film_id,
                "salle_id": salle_id,
                "date_heure": dh_debut.isoformat(),
                "duree_minutes": duree_minutes,
                "prix": prix
            }).execute()

            st.success(f"✅ Séance pour **{titre_choisi}** programmée le {date_seance.strftime('%d/%m/%Y')} à {heure_seance.strftime('%H:%M')} !")

        except Exception as err:
            st.error(f"❌ Échec de l'enregistrement : {str(err)}")


# ====================================================================
# ONGLET 2 : Gestion des Affiches & Miniatures
# ====================================================================
def _afficher_onglet_affiches(supabase):
    st.subheader("🖼️ Gestion des Affiches & Miniatures (Storage WebP)")

    try:
        res = supabase.table("films").select("id, titre, poster_url").execute()
        films = res.data or []
    except Exception as e:
        st.error(f"Erreur de chargement : {str(e)}")
        return

    if not films:
        st.info("Aucun film enregistré pour le moment.")
        return

    dict_films = {f["titre"]: f for f in films}
    titre_sel = st.selectbox("🎬 Film à modifier :", options=list(dict_films.keys()), key="sb_poster_film")
    film_actif = dict_films[titre_sel]

    col_prev, col_up = st.columns(2)

    with col_prev:
        st.caption("Affiche actuelle :")
        poster_actuel = film_actif.get("poster_url")
        if poster_actuel:
            st.image(poster_actuel, use_container_width=True)
        else:
            st.info("Aucune affiche enregistrée.")

    with col_up:
        st.markdown("##### 📤 Téléverser une nouvelle image")
        file_img = st.file_uploader(
            "Format accepté : PNG, JPG, WEBP (Redimensionnement 300x450)",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"upl_{film_actif['id']}"
        )

        if file_img and st.button("💾 Enregistrer l'affiche", key="btn_save_poster_vendeur"):
            with st.spinner("Compression WebP et téléversement en cours..."):
                try:
                    url_genere = uploader_et_associer_affiche(supabase, file_img, film_actif["id"])
                    st.success("✅ Affiche mise à jour avec succès !")
                    st.rerun()
                except Exception as err:
                    st.error(f"❌ Erreur : {str(err)}")


# ====================================================================
# ONGLET 3 : Importation JSON du Catalogue
# ====================================================================
def _afficher_onglet_import_json(supabase):
    st.subheader("📦 Importation en masse de films (JSON)")

    file_json = st.file_uploader("Sélectionner un fichier catalogue.json", type=["json"])

    if file_json:
        try:
            data = json.load(file_json)
            st.write(f"📄 **{len(data)}** film(s) détecté(s) dans le fichier.")

            if st.button("🚀 Lancer l'importation", type="primary"):
                compteur = 0
                for item in data:
                    supabase.table("films").insert({
                        "titre": item.get("titre"),
                        "genre": item.get("genre", "Drame"),
                        "description": item.get("description", ""),
                        "note": item.get("note", 7.0),
                        "published": True
                    }).execute()
                    compteur += 1

                st.cache_data.clear()
                st.success(f"✅ {compteur} film(s) importé(s) avec succès dans le catalogue Supabase !")

        except Exception as e:
            st.error(f"❌ Erreur lors de la lecture du fichier JSON : {str(e)}")


# ====================================================================
# POINT D'ENTRÉE PRINCIPAL : RENDER PAGE VENDEUR
# ====================================================================
def render_vendeur_page(supabase):
    """
    Fonction appelée par app.py lorsque st.session_state.role est 'vendeur' ou 'admin'.
    """
    st.title("🎥 Espace Vendeur & Gestion du Cinéma")
    st.caption("Gestion des séances, des affiches et importation du catalogue.")

    tab1, tab2, tab3 = st.tabs([
        "🗓️ Programmation Séances", 
        "🖼️ Affiches & Miniatures", 
        "📦 Importation Catalogue JSON"
    ])

    with tab1:
        _afficher_onglet_programmation(supabase)

    with tab2:
        _afficher_onglet_affiches(supabase)

    with tab3:
        _afficher_onglet_import_json(supabase)
               
