# catalogue.py
# Je gère l'affichage du catalogue public limité aux 9 films à l'affiche et le déclenchement des réservations.

import streamlit as st

def afficher_catalogue_public(supabase):
    """
    Affiche la grille des 9 films à l'affiche (published = true).
    """
    st.header("🍿 Films à l'affiche") 
        
    # Récupération des 9 films maximum
    res = (
    supabase.table("films")
    .select("*")
    .eq("published", True)
    .limit(9)
    .execute() )

    films = res.data
    
        
    if not films:
        st.info("Aucun film n'est actuellement publié à l'affiche.")
        return

    cols = st.columns(3)
    for idx, film in enumerate(films):
        with cols[idx % 3]:
            st.markdown(f"### {film.get('titre', 'Film')}")
            st.caption(f"Genre : {film.get('genre', 'N/A')} | Note : {film.get('note', 0.0)}/10")
            st.write(film.get("description", "Aucun résumé disponible."))
            
            if st.button("Réserver 1 place", key=f"btn_film_{film['id']}"):
                user = st.session_state.get("user")
                if not user:
                    st.warning("Veuillez vous connecter pour réserver une place.")
                else:
                    try:
                        # Nettoyage et réservation RPC atomique
                        supabase.rpc("nettoyer_reservations_expirees").execute()
                        
                        # Recherche d'une séance pour ce film
                        seances = supabase.table("seances").select("id").eq("film_id", film["id"]).limit(1).execute().data
                        if not seances:
                            st.error("Aucune séance n'est programmée pour ce film actuellement.")
                        else:
                            seance_id = seances[0]["id"]
                            res_rpc = supabase.rpc("reserver_places", {"p_seance_id": seance_id, "p_nb": 1}).execute()
                            st.success(f"🎟️ Réservation temporaire #{res_rpc.data} créée ! Rendez-vous dans 'Mon Espace Client'.")
                    except Exception as e:
                        st.error(f"Réservation impossible : {str(e)}")
