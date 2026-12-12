# catalogue.py
# Je gère l'affichage du catalogue public limité aux 9 films à l'affiche et le déclenchement des réservations.

# catalogue.py
# Je gère ici l'affichage du catalogue des films à l'affiche.

import streamlit as st

def afficher_catalogue_public(supabase):
    """
    Affiche la liste des films publiés à l'affiche.
    Incorpore une vérification pour éviter tout plantage si supabase est None.
    """
    st.header("🍿 Catalogue des films à l'affiche")

    # Protection contre un objet supabase non initialisé
    if not supabase:
        st.warning("⚠️ La connexion Supabase n'est pas configurée dans .streamlit/secrets.toml")
        return

    # Récupération sécurisée des films
    try:
        res = supabase.table("films").select("*").eq("published", True).limit(9).execute()
        films = res.data or []
    except Exception as err:
        st.error(f"❌ Erreur de chargement du catalogue : {str(err)}")
        return

    if not films:
        st.info("Aucun film à l'affiche pour le moment.")
        return

    # Affichage en grille de 3 colonnes
    cols = st.columns(3)
    for idx, film in enumerate(films):
        with cols[idx % 3]:
            st.subheader(film.get("titre", "Film"))
            st.caption(f"Genre : {film.get('genre', 'N/A')} | Note : {film.get('note', 0.0)}/10")
            st.write(film.get("description", ""))

            if st.button("Réserver 1 place", key=f"btn_film_{film['id']}"):
                user = st.session_state.get("user")
                if not user:
                    st.warning("Veuillez vous connecter pour effectuer une réservation.")
                else:
                    try:
                        res_rpc = supabase.rpc("reserver_places", {
                            "p_seance_id": film["id"],
                            "p_nb": 1
                        }).execute()
                        st.success("Réservation effectuée avec succès !")
                    except Exception as exc:
                        st.error(f"Erreur lors de la réservation : {str(exc)}")
