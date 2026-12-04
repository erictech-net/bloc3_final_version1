import streamlit as st

import admin
import catalogue
import page_client
import login
import registre
import vendeur

from supabase_client import (
    clear_login,
    get_context,
    new_supabase_client,
)


#---------------- THEME & STYLE -----------------------------------
[theme]

# Couleur des boutons, liens et éléments actifs
primaryColor = "#D8B46A"

# Fond principal de l'application
backgroundColor = "#100C18"

# Fond des cartes, menus et sections secondaires
secondaryBackgroundColor = "#1F2930"

# Texte principal
textColor = "#FFF9ED"

# Police moderne
font = "sans serif"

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
        login.render()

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
            "À l’affiche"
        ]

    else:
        # Ici, le rôle est forcément "client"
        pages = [
            "À l’affiche",
            "Mes réservations"
        ]

    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        pages
    )

    # Rendu des pages
    if page == "Administration":
        admin.render()

    elif page == "Espace vendeur":
        vendeur.render()

    elif page == "Mes réservations":
        page_client.render()

    elif page == "À l’affiche":
        catalogue.afficher_catalogue(client)
st.divider()
st.markdown(
    "<div style='background: linear-gradient(90deg, #0a3d2e, #4a148c); padding: 10px; border-radius: 8px; text-align: center;'>\n"
    "    <p style='color: white; margin: 0; font-weight: bold;'>CinéCréa © 2026  ✨  Conçu pour des publics spécifiques, en nombre restreint. — Tous droits réservés</p>\n"
    "    <p style='color: white; margin: 5px 0 0 0; font-size: 0.85em; opacity: 0.9;'>Projet académique issu de cours de développement.</p>\n"
    "</div>",
    unsafe_allow_html=True
)
