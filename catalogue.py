# catalogue.py
# Je gère l'affichage du catalogue public limité aux 9 films à l'affiche et le déclenchement des réservations.

# catalogue.py
# Je gère ici l'affichage du catalogue des films à l'affiche.
# Raison : Ajouter des garde-fous pour éviter les plantages si la connexion Supabase échoue ou vaut None.

import streamlit as st

def afficher_catalogue_public(supabase):
    """
    J'affiche la grille des films publiés (published = true).
    Je vérifie préalablement que le client Supabase est valide.
    """
    st.header("🍿 Catalogue des films à l'affiche")

    # 1. Vérification défensive de l'instance Supabase
    if not supabase:
        st.warning("⚠️ La connexion à Supabase n'est pas initialisée. Vérifiez votre fichier .streamlit/secrets.toml.")
        return

    # 2. Récupération sécurisée des films depuis la table PostgreSQL
    try:
        res = supabase.table("films").select("*").eq("published", True).limit(9).execute()
        films = res.data or []
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du catalogue : {str(e)}")
        return

    # 3. Cas où aucun film n'est publié
    if not films:
        st.info("Aucun film n'est actuellement publié à l'affiche dans le catalogue.")
        return

    # 4. Affichage sous forme de grille dynamique (3 colonnes)
    cols = st.columns(3)
    for idx, film in enumerate(films):
        with cols[idx % 3]:
            with st.container():
                # Affiche le poster si l'URL est disponible
                poster = film.get("poster_url")
                if poster:
                    st.image(poster, use_container_width=True)
                
                st.subheader(film.get("titre", "Film sans titre"))
                st.caption(f"🎭 **Genre** : {film.get('genre', 'N/A')} | ⭐ **Note** : {film.get('note', 0.0)}/10")
                st.write(film.get("description", "Aucun résumé disponible."))

                # Bouton de réservation temporaire
                if st.button("🎟️ Réserver 1 place", key=f"btn_res_cat_{film['id']}"):
                    user = st.session_state.get("user")
                    if not user:
                        st.warning("Veuillez vous connecter pour effectuer une réservation.")
                    else:
                        try:
                            # Nettoyage automatique des réservations temporaires expirées
                            supabase.rpc("nettoyer_reservations_expirees").execute()

                            # Recherche d'une séance active pour ce film
                            seances = supabase.table("seances").select("id").eq("film_id", film["id"]).limit(1).execute().data
                            
                            if not seances:
                                st.error("Aucune séance programmée pour ce film actuellement.")
                            else:
                                seance_id = seances[0]["id"]
                                res_rpc = supabase.rpc("reserver_places", {
                                    "p_seance_id": seance_id,
                                    "p_nb": 1
                                }).execute()
                                st.success(f"✅ Réservation temporaire #{res_rpc.data} créée ! Rendez-vous dans 'Mon Espace Client'.")
                        except Exception as err:
                            st.error(f"Impossible de réserver : {str(err)}")
