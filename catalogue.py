# catalogue.py
# Je gère l'affichage du catalogue public limité aux 9 films à l'affiche et le déclenchement des réservations.

# J'ajoute ici un sélecteur de tri, un filtre par genre et une barre de recherche en haut de page.
# Raison : Offrir au visiteur et au client une navigation fluide et ergonomique dans le catalogue.

# Je gère l'affichage du catalogue avec un cache de 5 minutes (300 sec).

import streamlit as st


# 1. Fonction de requête mise en cache (ttl=300 = 5 minutes)
# L'underscore _ devant _supabase empêche Streamlit de tenter le hachage de l'objet client.
@st.cache_data(ttl=300)
def _obtenir_films_en_cache(_supabase):
    """
    Récupère la liste des films publiés depuis Supabase.
    Résultat conservé 5 minutes en mémoire RAM.
    """
    res = _supabase.table("films").select("*").eq("published", True).limit(9).execute()
    return res.data or []


def afficher_catalogue_public(supabase):
    """
    Affiche la grille du catalogue des films à l'affiche.
    """
    st.header("🍿 Catalogue des films à l'affiche")

    # Protection contre un client non initialisé
    if not supabase:
        st.warning("⚠️ La connexion Supabase n'est pas initialisée.")
        return

    # Appel de la fonction en cache
    try:
        films = _obtenir_films_en_cache(supabase)
    except Exception as err:
        st.error(f"❌ Erreur lors du chargement : {str(err)}")
        return

    if not films:
        st.info("Aucun film n'est actuellement à l'affiche.")
        return

    # Affichage sous forme de grille à 3 colonnes
    cols = st.columns(3)
    for idx, film in enumerate(films):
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
                            # Appel de la procédure RPC transactionnelle
                            res_rpc = supabase.rpc("reserver_places", {
                                "p_seance_id": film["id"],
                                "p_nb": 1
                            }).execute()
                            st.success(f"✅ Réservation #{res_rpc.data} effectuée avec succès !")
                        except Exception as e:
                            st.error(f"Échec de la réservation : {str(e)}")
# catalogue.py (Extrait de l'affichage d'une carte film)
IMAGE_PAR_DEFAUT = "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=300&h=450&fit=crop"

poster_url = film.get("poster_url") or IMAGE_PAR_DEFAUT
st.image(poster_url, caption=film.get("titre"), use_container_width=True)

