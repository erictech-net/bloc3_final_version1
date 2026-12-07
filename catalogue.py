import streamlit as st
from supabase import create_client


    """Affiche les films publiés.
    db : client Supabase (et non le tuple renvoyé par require_context()).

    base_URL = "[SUPABASE_URL]"
    base_PUBLISHABLE_KEY = "[SUPABASE_PUBLISHABLE_KEY]"
    supabase = create_client(base_URL, base_PUBLISHABLE_KEY)
    reponse = supabase.table("films").select("*").execute()
    """

import streamlit as st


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

    except Exception as exc:
        st.error("Impossible de charger le catalogue pour le moment.")
        st.caption(f"Détail technique : {exc}")
        return

    if not films:
        st.info("Aucun film n’est à l’affiche.")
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

