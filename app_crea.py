
# la bannière RGPD, le catalogue public, l'espace vendeur et l'espace client.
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

# ***************************************************************
# 1. CONFIGURATION DE LA PAGE STREAMLIT
# ====================================================================
st.set_page_config(
    page_title="CinéCréa",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)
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

# ====================================================================
# 2. INITIALISATION ET CACHE DU CLIENT SUPABASE
# ====================================================================
@st.cache_resource
def init_supabase() -> Client:
    """Initialise l'instance unique du client Supabase depuis secrets.toml."""
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        st.error("⚠️ Secrets Supabase manquants. Veuillez vérifier votre fichier .streamlit/secrets.toml")
        st.stop()
    return create_client(url, key)

supabase = init_supabase()


# ====================================================================
# 3. GESTION DE SESSION & SÉCURITÉ DES RÔLES
# ====================================================================
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = "visiteur"

def obtenir_role_utilisateur(user_id: str) -> str:
    """
    Récupère le rôle de l'utilisateur depuis la table public.profiles.
    Utilise .maybe_single() pour éviter l'erreur PGRST116 si le profil n'existe pas encore.
    """
    try:
        res = supabase.table("profiles").select("role").eq("id", user_id).maybe_single().execute()
        if res and res.data:
            return res.data.get("role", "client")
        return "client"
    except Exception:
        return "client"


# ====================================================================
# 4. EN-TÊTE GLOBAL & BANNIÈRE RGPD (Affichés sur toutes les pages)
# ====================================================================
afficher_banniere_rgpd()

# Lecteur audio 100% local (s'affiche si l'utilisateur l'a autorisé dans ses choix RGPD)
afficher_lecteur_audio_local(
    "Cinéma Premier",
    "Bienvenue sur la plateforme du Cinéma Premier. Consultez les films à l'affiche et réservez vos séances en ligne."
)


# ====================================================================
# 5. BARRE LATÉRALE (SIDEBAR) : AUTHENTIFICATION & NAVIGATION
# ====================================================================
st.sidebar.title("🎬 Cinéma Premier")

# A. Formulaire de connexion pour les visiteurs non authentifiés
if not st.session_state.user:
    st.sidebar.subheader("🔑 Connexion Client / Vendeur")
    with st.sidebar.form("form_login"):
        email = st.text_input("Adresse e-mail")
        password = st.text_input("Mot de passe", type="password")
        btn_login = st.form_submit_button("Se connecter", use_container_width=True)

        if btn_login:
            try:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.user = res.user
                st.session_state.role = obtenir_role_utilisateur(res.user.id)
                st.success("Connexion réussie !")
                st.rerun()
            except Exception:
                st.error("Identifiants incorrects ou compte non confirmé.")

# B. Menu pour les utilisateurs connectés
else:
    st.sidebar.success(f"👤 **{st.session_state.user.email}**")
    st.sidebar.caption(f"Rôle : `{st.session_state.role.upper()}`")

    # Options de navigation selon le rôle
    options_nav = ["🍿 Catalogue Public"]
    
    if st.session_state.role in ["vendeur", "admin"]:
        options_nav.append("🎥 Espace Vendeur")
    
    if st.session_state.role in ["client", "vendeur", "admin"]:
        options_nav.append("🎟️ Mon Espace Client")

    choix_page = st.sidebar.radio("Navigation", options=options_nav)

    if st.sidebar.button("🚪 Déconnexion", use_container_width=True):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.session_state.role = "visiteur"
        st.rerun()


# ====================================================================
# 6. ROUTAGE CENTRALISÉ DES PAGES
# ====================================================================
if st.session_state.user:
    if choix_page == "🎥 Espace Vendeur":
        render_vendeur_page(supabase)
    elif choix_page == "🎟️ Mon Espace Client":
        render_client_page(supabase)
    else:
        afficher_catalogue_public(supabase)
else:
    # Mode Visiteur : Catalogue public uniquement
    afficher_catalogue_public(supabase)
