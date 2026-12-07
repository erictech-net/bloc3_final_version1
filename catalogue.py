import streamlit as st


def afficher_catalogue(db):
    """Affiche les films publiés.

    db : client Supabase, transmis depuis app_crea.py.
    """
    st.title("🎬 À l’affiche 🕺")
    st.caption("Choisissez un film pour découvrir le programme du cinéma.")

    # 1. Chargement des films publiés
    try:
        result = (
            db.table("films")
            .select("id,titre,genre,description,note")
            .eq("published", True)
            .order("titre")
            .execute()
        )
        films = result.data or []
    except Exception as exc:
        st.error("Impossible de charger le catalogue pour le moment.")
        st.caption(f"Détail technique : {exc}")
        return

    if not films:
        st.info("Aucun film n’est à l’affiche.")
        return

    # 2. Filtres : genre et recherche texte
    genres = sorted({f["genre"] for f in films if f.get("genre")})

    col_genre, col_recherche = st.columns(2)
    with col_genre:
        genre_choisi = st.selectbox("Genre", ["Tous les genres", *genres])
    with col_recherche:
        recherche = st.text_input("Rechercher un film", placeholder="Ex. raclette")

    films_affiches = films

    if genre_choisi != "Tous les genres":
        films_affiches = [f for f in films_affiches if f.get("genre") == genre_choisi]

    terme = recherche.strip().casefold()
    if terme:
        films_affiches = [
            f for f in films_affiches
            if terme in (f.get("titre") or "").casefold()
            or terme in (f.get("description") or "").casefold()
        ]

    if not films_affiches:
        st.info("Aucun film ne correspond à votre recherche.")
        return

    st.caption(f"{len(films_affiches)} film(s) trouvé(s)")

    # 3. Affichage des films
    for film in films_affiches:
        with st.container(border=True):
            st.subheader(film.get("titre") or "Film sans titre")

            infos = []
            if film.get("genre"):
                infos.append(film["genre"])
            if film.get("note") is not None:
                infos.append(f"★ {film['note']}")
            if infos:
                st.caption(" · ".join(infos))

            st.write(film.get("description") or "Résumé à venir.")

            if st.button("Choisir ce film", key=f"choisir_{film['id']}"):
                st.session_state["film_a_reserver"] = film
                st.success("Film sélectionné. Ouvrez « Réserver » dans le menu à gauche.")
