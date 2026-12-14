# catalogue.py
# Affichage du catalogue public en grille  de 3 colonnes sur 3 rangées.

import streamlit as st

# Image d'affiche par défaut si l'URL est absente dans Supabase
IMAGE_PAR_DEFAUT = "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=300&h=450&fit=crop"


# ******************************************************************
# CACHE & REQUÊTE SÉCURISÉE (Limite stricte 9 films)
# ****************************************************************
@st.cache_data(ttl=300)
def _obtenir_films_en_cache(_supabase):
    """
    Récupère au maximum 9 films publiés depuis Supabase.
    Sélection des colonnes publiques uniquement.
    """
    res = (
        _supabase.table("films")
        .select("id, titre, genre, description, note, poster_url")
        .eq("published", True)
        .limit(12)
        .execute()
    )
    return res.data or []


# *****************************************************************=
# COMPOSANT CATALOGUE (je mets 3 Colonnes x 3 Rangées)
# ====================================================================
def afficher_catalogue_public(supabase):
    """
    J'affiche le catalogue dans une grille 3x3 identique et symétrique.
    """
    st.header("🍿 Catalogue des films à l'affiche   📽️ ")
    st.success("🕺 Prêt pour une belle séance entre proches ? Sélectionnez votre film et identifiez-vous en haut à gauche pour réserver vos places.")


    if not supabase:
        st.warning("⚠️ Connexion Supabase non initialisée.")
        return

    # 1. Chargement des données depuis le cache
    try:
        all_films = _obtenir_films_en_cache(supabase)
    except Exception as e:
        st.error(f"❌ Erreur de chargement : {str(e)}")
        return

    if not all_films:
        st.info("Aucun film n'est actuellement à l'affiche.")
        return

    # 2. BARRE DE RECHERCHE, FILTRES & TRI
    st.markdown("##### 🔍 Rechercher & Filtrer")
    col_search, col_genre, col_sort = st.columns(3)

    with col_search:
        recherche = st.text_input("🔎 Mot-clé", placeholder="Titre...", key="cat_search_input").strip().lower()

    with col_genre:
        genres = ["Tous"] + sorted(list({f.get("genre", "Autre") for f in all_films if f.get("genre")}))
        genre_sel = st.selectbox("🎭 Genre", options=genres, key="cat_genre_select")

    with col_sort:
        tri_sel = st.selectbox(
            "📊 Trier par",
            options=["Note la plus haute", "Titre (A-Z)"],
            key="cat_sort_select"
        )

    # 3. Filtrage & Tri
    films_filtres = list(all_films)

    if recherche:
        films_filtres = [
            f for f in films_filtres
            if recherche in f.get("titre", "").lower() or recherche in f.get("description", "").lower()
        ]

    if genre_sel != "Tous":
        films_filtres = [f for f in films_filtres if f.get("genre") == genre_sel]

    if tri_sel == "Note la plus haute":
        films_filtres.sort(key=lambda x: x.get("note", 0.0), reverse=True)
    elif tri_sel == "Titre (A-Z)":
        films_filtres.sort(key=lambda x: x.get("titre", "").lower())

    # Conservation des 9 premiers résultats
    films_filtres = films_filtres[:9]

    st.caption(f"Affichage de **{len(films_filtres)}** film(s) (Grille 3x3).")

    if not films_filtres:
        st.warning("Aucun film ne correspond à votre recherche.")
        return

    # 4. AFFICHAGE EN GRILLE STRICUTE (RANGÉES DE 3 COLONNES)
    # On découpe la liste par paquets de 3 éléments
    for i in range(0, len(films_filtres), 3):
        cols = st.columns(3)
        groupe_3_films = films_filtres[i:i + 3]

        for idx, film in enumerate(groupe_3_films):
            with cols[idx]:
                with st.container(border=True):
                    # Image avec hauteur et ratio identiques
                    poster = film.get("poster_url") or IMAGE_PAR_DEFAUT
                    st.image(poster, use_container_width=True)

                    # Titre et métadonnées
                    st.subheader(film.get("titre", "Titre non spécifié"))
                    st.caption(f"🎭 **{film.get('genre', 'N/A')}** | ⭐ **{film.get('note', 0.0)}/10**")

                    # Description tronquée de manière homogène (80 caractères max)
                    desc = film.get("description", "")
                    st.write(desc[:80] + "..." if len(desc) > 80 else desc)

                    # Bouton d'action standardisé
                    if st.button("🎟️ Réserver 1 place", key=f"btn_res_cat_{film['id']}", use_container_width=True):
                        user = st.session_state.get("user")
                        if not user:
                            st.warning("🔒 Connexion requise pour réserver.")
                        else:
                            try:
                                res_rpc = supabase.rpc("reserver_places", {
                                    "p_seance_id": film["id"],
                                    "p_nb": 1
                                }).execute()
                                st.success(f"✅ Réservation #{res_rpc.data} effectuée !")
                            except Exception as err:
                                st.error(f"❌ Erreur de la réservation : {str(err)}")
