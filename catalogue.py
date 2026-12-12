# catalogue.py
# Je gère l'affichage du catalogue public limité aux 9 films à l'affiche et le déclenchement des réservations.

# J'ajoute ici un sélecteur de tri, un filtre par genre et une barre de recherche en haut de page.
# Raison : Offrir au visiteur et au client une navigation fluide et ergonomique dans le catalogue.

@st.cache_data(ttl=300)  # Conserve le catalogue 5 minutes en mémoire sans requêter Supabase
def charger_catalogue_en_cache(_supabase):
    res = _supabase.table("films").select("id, titre, genre, note, description, poster_url").eq("published", True).execute()
    return res.data or []

def afficher_catalogue_public(supabase):
    st.header("🍿 Catalogue à l'affiche")
    
    # Lecture instantanée depuis le cache local Streamlit
    films = charger_catalogue_en_cache(supabase)
        # Réinitialisation du cache si un Vendeur/Admin publie une nouvelle affiche :
    # st.cache_data.clear()
    if not supabase:
        st.warning("⚠️ La connexion à Supabase n'est pas initialisée. Vérifiez votre fichier secrets.toml ou .env.")
        return

    # 1. Récupération des films publiés
    try:
        res = supabase.table("films").select("*").eq("published", True).execute()
        all_films = res.data or []
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du catalogue : {str(e)}")
        return

    if not all_films:
        st.info("Aucun film n'est actuellement publié à l'affiche.")
        return

    # 2. SECTEUR DE RECHERCHE, FILTRAGE ET TRI (En haut de page)
    st.markdown("##### 🔍 Rechercher & Filtrer les films")
    col_search, col_genre, col_sort = st.columns([2, 1, 1])

    with col_search:
        recherche = st.text_input("🔎 Mot-clé (Titre, résumé...)", placeholder="ex: Odyssée, Amour...").strip().lower()

    with col_genre:
        genres_disponibles = ["Tous"] + sorted(list({f.get("genre", "Autre") for f in all_films if f.get("genre")}))
        genre_selectionne = st.selectbox("🎭 Genre", options=genres_disponibles)

    with col_sort:
        tri_selectionne = st.selectbox(
            "📊 Trier par",
            options=["Note la plus haute", "Titre (A-Z)", "Plus récents"]
        )

    # 3. Application des filtres en Python
    films_filtres = all_films

    # Filtre par mot-clé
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

    st.caption(f"Affichage de **{len(films_filtres)}** film(s) sur {len(all_films)} au total.")

    if not films_filtres:
        st.warning("Aucun film ne correspond à vos critères de recherche.")
        return

    # 4. Affichage en grille de 3 colonnes
    cols = st.columns(3)
    for idx, film in enumerate(films_filtres[:9]):  # Limite d'affichage aux 9 premiers
        with cols[idx % 3]:
            with st.container():
                poster = film.get("poster_url")
                if poster:
                    st.image(poster, use_container_width=True)
                
                st.subheader(film.get("titre", "Film sans titre"))
                st.caption(f"🎭 **{film.get('genre', 'N/A')}** | ⭐ **{film.get('note', 0.0)}/10**")
                st.write(film.get("description", "Aucun résumé disponible."))

                if st.button("🎟️ Réserver 1 place", key=f"btn_res_cat_{film['id']}"):
                    user = st.session_state.get("user")
                    if not user:
                        st.warning("Veuillez vous connecter pour effectuer une réservation.")
                    else:
                        try:
                            supabase.rpc("nettoyer_reservations_expirees").execute()
                            seances = supabase.table("seances").select("id").eq("film_id", film["id"]).limit(1).execute().data
                            
                            if not seances:
                                st.error("Aucune séance programmée pour ce film actuellement.")
                            else:
                                seance_id = seances["id"]
                                res_rpc = supabase.rpc("reserver_places", {"p_seance_id": seance_id, "p_nb": 1}).execute()
                                st.success(f"✅ Réservation temporaire #{res_rpc.data} créée ! Rendez-vous dans 'Mon Espace Client'.")
                        except Exception as err:
                            st.error(f"Impossible de réserver : {str(err)}")
