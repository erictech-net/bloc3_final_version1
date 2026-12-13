# catalogue.py
# Module d'affichage du catalogue public avec sécurité renforcée et limite à 9 films.

import streamlit as st

# Image d'affiche par défaut si l'URL est manquante ou invalide
IMAGE_PAR_DEFAUT = "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=300&h=450&fit=crop"


# ====================================================================
# CACHE & REQUÊTE SÉCURISÉE (Limite stricte à 9 films)
# ====================================================================
@st.cache_data(ttl=300)
def _obtenir_films_en_cache(_supabase):
    """
    Récupère au maximum 9 films publiés depuis Supabase.
    Sélection explicite des colonnes publiques uniquement pour la sécurité.
    """
    res = (
        _supabase.table("films")
        .select("id, titre, genre, description, note, poster_url")
        .eq("published", True)
        .limit(9)  # 🔒 Limite stricte côté base de données
        .execute()
    )
    return res.data or []


# ====================================================================
# AFFICHAGE DU CATALOGUE
# ====================================================================
def afficher_catalogue_public(supabase):
    """
    Affiche la grille de 9 films maximum avec filtres et recherche sécurisée.
    """
    st.header("🍿 Catalogue des films à l'affiche")

    if not supabase:
        st.warning("⚠️ La connexion à Supabase n'est pas initialisée.")
        return

    # 1. Chargement sécurisé depuis le cache
    try:
        all_films = _obtenir_films_en_cache(supabase)
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du catalogue : {str(e)}")
        return

    if not all_films:
        st.info("Aucun film n'est actuellement publié à l'affiche.")
        return

    # 2. BARRE DE RECHERCHE & FILTRES
    st.markdown("##### 🔍 Rechercher & Filtrer")
    col_search, col_genre, col_sort = st.columns(3)

    with col_search:
        recherche = st.text_input("🔎 Mot-clé", placeholder="Titre...", key="cat_search_input").strip().lower()

    with col_genre:
        genres_disponibles = ["Tous"] + sorted(list({f.get("genre", "Autre") for f in all_films if f.get("genre")}))
        genre_selectionne = st.selectbox("🎭 Genre", options=genres_disponibles, key="cat_genre_select")

    with col_sort:
        tri_selectionne = st.selectbox(
            "📊 Trier par",
            options=["Note la plus haute", "Titre (A-Z)"],
            key="cat_sort_select"
        )

    # 3. Filtrage en mémoire Python (sur le sous-ensemble sécurisé de 9 films)
    films_filtres = list(all_films)

    if recherche:
        films_filtres = [
            f for f in films_filtres
            if recherche in f.get("titre", "").lower() or recherche in f.get("description", "").lower()
        ]

    if genre_selectionne != "Tous":
        films_filtres = [f for f in films_filtres if f.get("genre") == genre_selectionne]

    if tri_selectionne == "Note la plus haute":
        films_filtres.sort(key=lambda x: x.get("note", 0.0), reverse=True)
    elif tri_selectionne == "Titre (A-Z)":
        films_filtres.sort(key=lambda x: x.get("titre", "").lower())

    # Garantir qu'on n'affiche jamais plus de 9 films sur la page
    films_filtres = films_filtres[:9]

    st.caption(f"Affichage de **{len(films_filtres)}** film(s) (limite de 9 films grand public).")

    if not films_filtres:
        st.warning("Aucun film ne correspond à vos critères.")
        return

    # 4. GRILLE D'AFFICHAGE (3 colonnes)
    cols = st.columns(3)
    for idx, film in enumerate(films_filtres):
        with cols[idx % 3]:
            with st.container():
                poster = film.get("poster_url") or IMAGE_PAR_DEFAUT
                st.image(poster, use_container_width=True)

                st.subheader(film.get("titre", "Film sans titre"))
                st.caption(f"🎭 **{film.get('genre', 'N/A')}** | ⭐ **{film.get('note', 0.0)}/10**")

                desc = film.get("description", "Aucun résumé disponible.")
                st.write(desc[:100] + "..." if len(desc) > 100 else desc)

                # Bouton de réservation sécurisé
                if st.button("🎟️ Réserver 1 place", key=f"btn_res_cat_{film['id']}", use_container_width=True):
                    user = st.session_state.get("user")
                    if not user:
                        st.warning("🔒 Connexion requise pour réserver une place.")
                    else:
                        try:
                            # Procédure RPC sécurisée
                            res_rpc = supabase.rpc("reserver_places", {
                                "p_seance_id": film["id"],
                                "p_nb": 1
                            }).execute()
                            st.success(f"✅ Réservation #{res_rpc.data} effectuée !")
                        except Exception as err:
                            st.error(f"❌ Échec de la réservation : {str(err)}")
