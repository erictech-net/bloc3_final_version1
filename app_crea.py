# app.py
# Je centralise ici l'initialisation de la page, le rechargement d'état (st.rerun),
# l'injection de la charte visuelle, l'authentification et l'aiguillage dynamique des rôles.

import streamlit as st
from supabase_client import new_supabase_client as get_supabase_client
from theme import appliquer_charte_graphique, afficher_header, afficher_footer
from rgpd_consentement import afficher_banniere_rgpd, afficher_lecteur_audio_local
from connexion_base import se_connecter_utilisateur
from catalogue import afficher_catalogue_public
from registre import afficher_formulaire_inscription
from page_client import render_client_page
from vendeur import render_vendeur_page
from admin import render_admin_page
from espace_client import render_client_page


# Routage selon le rôle en session
if st.session_state.role == "vendeur":
    render_vendeur_page(supabase)
elif st.session_state.role == "client":
    render_client_page(supabase)
else:
    afficher_catalogue_public(supabase)

#

# 1. Configuration initiale de la page Streamlit
st.set_page_config(
    page_title="CinéCréa 📽️ votre espace de partage pour vivre ensemble des moments forts, sur grand écran. 🕺  ",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)
# 1. En-tête et bannière RGPD
# 2. Lecteur vocal local de page (ne s'affichera que si l'utilisateur ne l'a pas désactivé dans la RGPD)
# 2. Application de la charte visuelle sombre & dorée et de la bannière RGPD
appliquer_charte_graphique()
afficher_banniere_rgpd()
afficher_header()
afficher_lecteur_audio_local(
    "CinéCréa votre espace Grand Ecran",
    "Bienvenue sur la plateforme du CinéCréa 🕺 . Parcourez notre catalogue et réservez vos places en ligne."
)

# 3. Initialisation du client Supabase
# ATTENTION : Je mets bien les parenthèses () pour exécuter la fonction et obtenir le client connecté !
supabase = get_supabase_client()

# 4. Initialisation sécurisée de l'état de session (st.session_state)
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = "visiteur"

# 5. Barre latérale de navigation et d'authentification
st.sidebar.title("🎬 Navigation 📇 🗼 ")

if not st.session_state.user:
    with st.sidebar.expander("🔑 Connexion"):
        email = st.text_input("Adresse Email", key="input_login_email")
        password = st.text_input("Mot de passe", type="password", key="input_login_password")
        
        if st.button("Se connecter", key="btn_sidebar_login"):
            ok, msg, user_obj, role_str = se_connecter_utilisateur(supabase, email, password)
            if ok:
                st.session_state.user = user_obj
                st.session_state.role = role_str
                st.success(msg)
                # Je force le rechargement immédiat pour mettre à jour l'interface avec le rôle connecté
                st.rerun()
            else:
                st.error(msg)

    with st.sidebar.expander("📝 Créer un compte client"):
        afficher_formulaire_inscription(supabase)
else:
    st.sidebar.write(f"👤 **{st.session_state.user.email}**")
    st.sidebar.caption(f"Rôle actif : `{st.session_state.role}`")
    
    if st.sidebar.button("Se déconnecter", key="btn_sidebar_logout"):
        if supabase:
            try:
                supabase.auth.sign_out()
            except Exception:
                pass
        st.session_state.user = None
        st.session_state.role = "visiteur"
        # Je force le rechargement pour réinitialiser la session en mode visiteur
        st.rerun()

# 6. Aiguillage des vues selon le rôle de l'utilisateur connecté
role = st.session_state.role

if role == "admin":
    render_admin_page(supabase)
elif role == "vendeur":
    render_vendeur_page(supabase)
elif role == "client":
    render_client_page(supabase)
    st.divider()
    afficher_catalogue_public(supabase)
else:
    # Rôle visiteur anonyme
    afficher_catalogue_public(supabase)
# app.py (Fin du fichier)
# ... [Aiguillage des rôles] ...
# J'affiche le footer académique tout en bas de page
    afficher_footer()
