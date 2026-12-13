# catalogue.py
# catalogue.py
# Module d'affichage et de recherche du catalogue public des films.
# Gère :
# 1. Le cache RAM de 5 minutes (ttl=300) pour optimiser les performances Supabase.
# 2. La recherche par mot-clé, le filtrage par genre et le tri dynamique.
# 3. L'affichage en grille (3 colonnes) avec image de repli en cas d'affiche manquante.
# 4. La réservation temporaire de places avec contrôle d'authentification utilisateur.

import streamlit as st

# Image d'affiche par défaut (placeholder) si le film n'a pas d'image dans Supabase Storage
IMAGE_PAR_DEFAUT = "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=300&h=450&fit=crop"


# ====================================================================
# CACHE STREAMLIT : Conserve le catalogue 5 minutes en mémoire RAM
# ====================================================================
@st.cache_data(ttl=300)
def _obtenir_films_en_cache(_supabase):
    """
    Récupère les films publiés depuis Supabase.
    L'underscore devant '_supabase' empêche Streamlit de tenter un hachage de l'objet client.
    """
    res = _supabase.table("films").select("*").eq("published", True).execute()
    return res.data or []


# ====================================================================
# COMPOSANT PRINCIPAL : Catalogue Public
# ====================================================================
def afficher_catalogue_public(supabase):
    """
    Affiche le catalogue complet avec filtres, recherche, tri et grille de films.
    """
    st.header("🍿 Catalogue des films à l'affiche")

    if not supabase:
        st.warning("⚠️ La connexion à Supabase n'est pas initialisée.")
        return

    # 1. Chargement des films depuis le cache RAM
    try:
        all_films = _obtenir_films_en_cache(supabase)
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du catalogue : {str(e)}")
        return

    if not all_films:
        st.info("Aucun film n'est actuellement publié à l'affiche.")
        return

    # 2. SECTEUR DE RECHERCHE, FILTRAGE ET TRI (En haut de page)
    st.markdown("##### 🔍 Rechercher & Filtrer les films")
    col_search, col_genre, col_sort = st.columns(3)

    with col_search:
        recherche = st.text_input("🔎 Mot-clé", placeholder="Titre, résumé...", key="cat_search_input").strip().lower()

    with col_genre:
        genres_disponibles = ["Tous"] + sorted(list({f.get("genre", "Autre") for f in all_films if f.get("genre")}))
        genre_selectionne = st.selectbox("🎭 Genre", options=genres_disponibles, key="cat_genre_select")

    with col_sort:
        tri_selectionne = st.selectbox(
            "📊 Trier par",
            options=["Note la plus haute", "Titre (A-Z)", "Plus récents"],
            key="cat_sort_select"
        )

    # 3. Application des filtres en Python
    films_filtres = list(all_films)

    # Filtre par mot-clé (titre ou description)
    if recherche:
        films_filtres = [
            f for f in films_filtres
            if recherche in f.get("titre", "").lower() or recherche in f.get("description", "").lower()
        ]

    # Filtre par genre
    if genre_selectionne != "Tous":
        films_filtres = [f for f in films_filtres if f.get("genre") == genre_selectionne]

    # Application du tri
    if tri_selectionne == "Note la plus haute":
        films_filtres.sort(key=lambda x: x.get("note", 0.0), reverse=True)
    elif tri_selectionne == "Titre (A-Z)":
        films_filtres.sort(key=lambda x: x.get("titre", "").lower())
    elif tri_selectionne == "Plus récents":
        films_filtres.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    st.caption(f"Affichage de **{len(films_filtres)}** film(s) sur **{len(all_films)}** au total.")

    if not films_filtres:
        st.warning("Aucun film ne correspond à vos critères de recherche.")
        return

    # 4. Affichage sous forme de grille de 3 colonnes
    cols = st.columns(3)
    for idx, film in enumerate(films_filtres):
        with cols[idx % 3]:
            with st.container():
                # Gestion de l'affiche (utilisation de l'URL Supabase Storage ou de l'image de repli)
                poster = film.get("poster_url") or IMAGE_PAR_DEFAUT
                st.image(poster, use_container_width=True)

                st.subheader(film.get("titre", "Film sans titre"))
                st.caption(f"🎭 **{film.get('genre', 'N/A')}** | ⭐ **{film.get('note', 0.0)}/10**")

                # Description tronquée pour une hauteur de carte homogène
                description = film.get("description", "Aucun résumé disponible.")
                if len(description) > 120:
                    description = description[:120] + "..."
                st.write(description)

                # Bouton de réservation
                if st.button("🎟️ Réserver 1 place", key=f"btn_res_cat_{film['id']}", use_container_width=True):
                    user = st.session_state.get("user")
                    if not user:
                        st.warning("🔒 Veuillez vous connecter pour effectuer une réservation.")
                    else:
                        try:
                            # 1. Nettoyage automatique des réservations expirées
                            supabase.rpc("nettoyer_reservations_expirees").execute()

                            # 2. Recherche d'une séance disponible pour ce film
                            res_seances = supabase.table("seances").select("id").eq("film_id", film["id"]).limit(1).execute()
                            seances = res_seances.data or []

                            if not seances:
                                st.error("⚠️ Aucune séance n'est actuellement programmée pour ce film.")
                            else:
                                seance_id = seances[0]["id"]
                                # 3. Réservation via la procédure stockée RPC Supabase
                                res_rpc = supabase.rpc("reserver_places", {
                                    "p_seance_id": seance_id,
                                    "p_nb": 1
                                }).execute()

                                st.success(f"✅ Réservation temporaire #{res_rpc.data} créée ! Rendez-vous dans 'Mon Espace Client'.")
                        except Exception as err:
                            st.error(f"❌ Échec de la réservation : {str(err)}")


