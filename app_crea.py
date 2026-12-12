# app.py
# Je centralise l'initialisation de la page, l'authentification, le routage et le thème.

import streamlit as st
from supabase_client import _get_config, new_supabase_client
from theme import appliquer_charte_graphique, afficher_header
from rgpd_consentement import afficher_banniere_rgpd, afficher_lecteur_audio
from connexion_base import se_connecter_utilisateur
from registre import afficher_formulaire_inscription
from catalogue import afficher_catalogue_public
from page_client import render_client_page
from vendeur import render_vendeur_page
from admin import render_admin_page

# 1. Configuration initiale
st.set_page_config(page_title="Cinéma Premier", page_icon="🎬", layout="wide")

# 2. Application de la charte visuelle et de la bannière RGPD
appliquer_charte_graphique()
afficher_banniere_rgpd()
afficher_header()

# 3. Client Supabase
supabase = _get_supabase_client()

# 4. État de session
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = "visiteur"

# 5. Barre latérale de connexion et de navigation
st.sidebar.title("🎬 Navigation")

if not st.session_state.user:
    with st.sidebar.expander("🔑 Connexion"):
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Mot de passe", type="password", key="login_pwd")
        if st.button("Se connecter"):
            ok, msg, user_obj, role_str = se_connecter_utilisateur(supabase, email, password)
            if ok:
                st.session_state.user = user_obj
                st.session_state.role = role_str
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
    
    with st.sidebar.expander("📝 Inscription"):
        afficher_formulaire_inscription(supabase)
else:
    st.sidebar.write(f"👤 **{st.session_state.user.email}**")
    st.sidebar.caption(f"Rôle : `{st.session_state.role}`")
    if st.sidebar.button("Se déconnecter"):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.session_state.role = "visiteur"
        st.rerun()

# 6. Lecteur Audio d'accessibilité de page
afficher_lecteur_audio("Cinéma Premier", "Bienvenue sur la plateforme de réservation du cinéma. Parcourez les films à l'affiche et réservez vos séances.")

# 7. Aiguillage des vues selon le rôle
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
    afficher_catalogue_public(supabase)
