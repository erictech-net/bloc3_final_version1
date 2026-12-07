import streamlit as st
from supabase import create_client

def afficher_catalogue(db):
    """Affiche les films publiés.
    db : client Supabase (et non le tuple renvoyé par require_context()).

    base_URL = "[SUPABASE_URL]"
    base_PUBLISHABLE_KEY = "[SUPABASE_PUBLISHABLE_KEY]"
    supabase = create_client(base_URL, base_PUBLISHABLE_KEY)
    reponse = supabase.table("films").select("*").execute()
    """

def afficher_catalogue(db):
    st.title("🎬 À l’affiche 🕺")
    st.caption("Choisis un film pour découvrir le programme du cinéma.")

    try:
        result = (
            db.table("films")
            .select("id,titre,genre,description,note")
            .eq("published", True)
            .order("titre")
            .execute()
        )
        films = result.data or []

    except Exception as e:
        st.error(f"Impossible de charger les films : {e}")
        return

    if not films:
        st.info("Aucun film n’est actuellement à l’affiche.")
        return

    for film in films:
        st.subheader(film.get("titre", "Film sans titre"))

        if film.get("genre"):
            st.write(f"**Genre :** {film['genre']}")

        st.write(film.get("description") or "Résumé à venir.")
        st.write(f"⭐ Note : {film.get('note', 0)}/10")

        if st.button(
            "🎟️ Réserver",
            key=f"reserver_{film['id']}",
            use_container_width=True,
        ):
            st.session_state["film_a_reserver"] = film
            st.session_state["page_active"] = "Réserver"
            st.rerun()

        st.divider()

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
        films_affiches = [
            f for f in films_affiches if f.get("genre") == genre_choisi
        ]

    terme = recherche.strip().casefold()
    if terme:
        films_affiches = [
            f for f in films_affiches
            if terme in (f.get("titre") or "").casefold()
               or terme in (f.get("description") or "").casefold()
        ]

    st.caption(f"{len(films_affiches)} film(s) affiché(s) sur {len(films)}")

    if not films_affiches:
        st.info("Aucun film ne correspond à ta recherche.")
        return

    # 3. Affichage en grille de 3 colonnes
    for debut in range(0, len(films_affiches), 3):
        colonnes = st.columns(3)

        for colonne, film in zip(colonnes, films_affiches[debut:debut + 3]):
            with colonne:
                with st.container(border=True):
                    st.subheader(f"🎞️ {film.get('titre') or 'Film'}")
                    st.caption(film.get("genre") or "Cinéma")
                    st.write(film.get("description") or "Résumé à venir.")
                    st.write(f"⭐ Note : {film.get('note') or 6}/10")
