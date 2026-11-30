import streamlit as st



    # Garde ensuite ici le code existant pour les séances et réservations.

def afficher_catalogue(db):
    st.title("🎬 À l’affiche")
    st.caption("Choisis un film pour découvrir le programme du cinéma.")

    try:
        result = (
            db.table("films")
            .select("id, titre, genre, description, note")
            .eq("published", True)
            .order("titre")
            .execute()
        )
        films = result.data or []
    except Exception:
        st.error("Impossible de charger le catalogue pour le moment.")
        return

    if not films:
        st.info("Aucun film n’est à l’affiche.")
        return

    st.caption(f"{len(films)} films à découvrir")

    genres = sorted({film["genre"] for film in films if film.get("genre")})
    genre_choisi = st.selectbox("Genre", ["Tous les genres", *genres])
    recherche = st.text_input("Rechercher un film", placeholder="Ex. raclette")

    films_affiches = films

    if genre_choisi != "Tous les genres":
        films_affiches = [
            film for film in films_affiches
            if film.get("genre") == genre_choisi
        ]

    if recherche.strip():
        terme = recherche.strip().casefold()
        films_affiches = [
            film for film in films_affiches
            if terme in (film.get("titre") or "").casefold()
            or terme in (film.get("description") or "").casefold()
        ]

    if not films_affiches:
        st.info("Aucun film ne correspond à ta recherche.")
        return

    for debut in range(0, len(films_affiches), 3):
        colonnes = st.columns(3)

        for colonne, film in zip(colonnes, films_affiches[debut:debut + 3]):
            with colonne:
                with st.container(border=True):
                    st.subheader(f"🎞️ {film.get('titre', 'Film')}")
                    st.caption(film.get("genre", "Cinéma"))
                    st.write(film.get("description") or "Résumé à venir.")
                    st.write(f"⭐ Note : {film.get('note', 0)}/10")
