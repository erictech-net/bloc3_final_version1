import streamlit as st
#from supabase_client import new_supabase_client

import admin
import catalogue
import connexion_base
import registre
import vendeur
from theme import apply_theme
from supabase_client import (
    _get_config,
    new_supabase_client,
    clear_login,
    save_session,
    sign_in,
    sign_out,
    get_context,
    require_context,
    )
import page_client
#---------------- THEME & STYLE -----------------------------------
st.markdown("""
<style>
.bottom-page {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-top: 48px;
    padding: 16px 0;
    border-top: 1px solid #ECCB80;
    color: #FFFDF7;
    font-size: 13px;
}

.bottom-page strong {
    color: #ECCB80;
    font-weight: 600;
}

.bottom-page span {
    color: #E0D8E9;
}

.bottom-page .socials {
    display: flex;
    gap: 16px;
}

.bottom-page .socials a {
    color: #FFFDF7;
    text-decoration: none;
    transition: color 0.2s ease;
}

.bottom-page .socials a:hover {
    color: #ECCB80;
}

@media (max-width: 600px) {
    .bottom-page {
        flex-wrap: wrap;
    }

    .bottom-page span {
        order: 3;
        width: 100%;
    }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<footer class="bottom-page">
    <strong>Projet académique</strong>
    <span>En cours de test · Version bêta · Usage pédagogique</span>
    <div class="socials">
        <a href="#" aria-label="Instagram">Instagram</a>
        <a href="#" aria-label="Facebook">Facebook</a>
        <a href="#" aria-label="LinkedIn">LinkedIn</a>
    </div>
</footer>
""", unsafe_allow_html=True)

st.success("🕺⁉️ Votre prochaine séance de cinéma commence ici ! 🎬 Cliquez sur 👉🏻 « À l'affiche en haut 📜 » à gauche, ou sur la flèche sur votre téléphone, pour parcourir tous les films. Ensuite, créez votre compte et réservez votre place avant que les meilleures séances ne se remplissent ! ")
#------------------------------------------------------
# Entete de ma page
#------------------------------------------------------
st.markdown("""
<div class="top-page">
    <div>
        <h1>🎬 Cinéma<span>.</span></h1>
        <p>Votre prochaine séance commence ici.</p>
    </div>
    <div class="beta">VERSION BÊTA</div>
</div>
""", unsafe_allow_html=True)


st.write("***")

st.set_page_config(
    page_title="CINÉCREA 🗼",
    page_icon="🎬",
    layout="wide"
)
# fond en couleur
apply_theme()
st.write("CINECRÉA 🕺, un espace cinéma qui vous appartient, votre rendez-vous avec les histoires. Installez-vous, laissez-vous porter par l'écran et retrouvez la magie du grand écran. ")
st.header("Welcome to cinécréa")

# Message affiché après un st.rerun()
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


# Récupérer le contexte Supabase
ctx = get_context()


# ---------------------------------------------------------
# Utilisateur non connecté
# ---------------------------------------------------------

if ctx is None:
    if "choix" not in st.session_state:
        st.session_state.choix = "À l’affiche 🗼"

    with st.sidebar:
        st.title("🎬 Cinéma 🗼")
        st.caption("Votre prochaine séance commence ici 🕺 📽️ .")       
        st.divider()

        if st.button("🎞️ À l’affiche  ", use_container_width=True):
            st.session_state.choix = "À l’affiche"

        if st.button("🔐 Se connecter", use_container_width=True):
            st.session_state.choix = "Se connecter"

        if st.button("👤 Créer un compte", use_container_width=True):
            st.session_state.choix = "Créer un compte"

    choix = st.session_state.choix

    if choix == "À l’affiche":
        catalogue.afficher_catalogue(
            new_supabase_client()
        )

    elif choix == "Se connecter":
        connexion_base.render()

    elif choix == "Créer un compte":
        registre.render()


# ---------------------------------------------------------
# Utilisateur connecté
# ---------------------------------------------------------

else:
    client, user, profile = ctx

    # Récupérer le rôle depuis le profil Supabase
    role = profile.get("role")

    # Rôles autorisés
    roles_autorises = {
        "admin",
        "vendeur",
        "client"
    }

    # Vérification de sécurité
    if role not in roles_autorises:
        st.error(
            "Rôle utilisateur invalide ou non autorisé."
        )
        st.stop()

    st.sidebar.write(
        f"Connecté : "
        f"{st.session_state.get('user_email', '')}"
    )

    st.sidebar.caption(
        f"Rôle : {role}"
    )

    # Déconnexion
    if st.sidebar.button("Se déconnecter"):
        try:
            client.auth.sign_out()
        except Exception:
            pass

        clear_login()

        st.session_state["flash"] = (
            "Tu es déconnecté."
        )

        st.rerun()

    # Pages disponibles selon le rôle
    if role == "admin":
        pages = [
            "Administration",
            "À l’affiche"
        ]

    elif role == "vendeur":
        pages = [
            "Espace vendeur",
            "À l’affiche",
            "Réserver"
        ]

    else:
        # Ici, le rôle est forcément "client"
        pages = [
            "À l’affiche",
            "Mes réservations",
            "Reserver",
        ]

    # Navigation
    page = st.sidebar.radio(
    "Navigation",
    pages,
    key="page_active",
)

if page == "Administration":
    admin.render()

elif page == "Espace vendeur":
    vendeur.render()

elif page == "Mes réservations":
    page_client.render()

elif page == "À l’affiche":
    catalogue.afficher_catalogue(client)

elif page == "Réserver":
    film = st.session_state.get("film_a_reserver")

    if film is None:
        st.warning("Choisissez d’abord un film dans la section « À l’affiche ».")
    else:
        st.title(f"🎟️ Réserver : {film.get('titre', 'Film')}")

        # Remplacez cette fonction par celle qui affiche
        # votre véritable formulaire de réservation.
        page_client.afficher_formulaire_reservation(client, film)


        elif page == "À l’affiche":
            catalogue.afficher_catalogue(client)
        
st.success("🕺  ⁉️ Votre prochaine séance de cinéma commence ici ! 🎬 Cliquez sur 👉🏻 « À l'affiche en haut 📜 » à gauche, ou sur la flèche sur votre téléphone, pour parcourir tous les films. Ensuite, créez votre compte et réservez votre place avant que les meilleures séances ne se remplissent ! 📽️")

st.divider()
st.markdown(
    "<div style='background: linear-gradient(90deg, #0a3d2e, #4a148c); padding: 10px; border-radius: 8px; text-align: center;'>\n"
    "    <p style='color: white; margin: 0; font-weight: bold;'>CinéCréa © 2026  ✨  Conçu pour des publics spécifiques, en nombre restreint. — Tous droits réservés</p>\n"
    "    <p style='color: white; margin: 5px 0 0 0; font-size: 0.85em; opacity: 0.9;'>Projet académique issu de cours de développement.</p>\n"
    "</div>",
    unsafe_allow_html=True

   # def main() -> None:
    #apply_theme()
)
