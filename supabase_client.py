import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv
load_dotenv()

@st.cache_resource

def new_supabase_client() -> Client:
    """Crée un client Supabase avec la clé publique (publishable).
    La sécurité repose sur les politiques RLS côté base."""
    url = st.secrets["SUPABASE_URL"].strip()
    key = st.secrets["SUPABASE_PUBLISHABLE_KEY"].strip()

    if not url.startswith("https://"):
        raise RuntimeError("SUPABASE_URL doit utiliser HTTPS.")
    if not key:
        raise RuntimeError("Votre clé backend est vide.")

    return create_client(url, key)


def clear_login():
    """Supprime la session locale de Streamlit."""
    for key in ("access_token", "refresh_token", "user_email", "user_role"):
        st.session_state.pop(key, None)


def save_session(session):
    """Mémorise les jetons dans st.session_state (propre à chaque navigateur)."""
    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token


def get_context(required_role=None):
    """Vérifie la session et retourne (client, user, profile), ou None."""
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")

    if not access_token or not refresh_token:
        return None

    try:
        client = new_supabase_client()

        # set_session renouvelle le jeton si nécessaire.
        response = client.auth.set_session(access_token, refresh_token)
        session = response.session

        if session is None or not session.access_token:
            clear_login()
            return None

        save_session(session)

        # Validation du JWT auprès de Supabase Auth.
        user = client.auth.get_user(session.access_token).user
        if user is None:
            clear_login()
            return None

        # Le JWT est transmis à PostgREST : la RLS s'applique à cet utilisateur.
        client.postgrest.auth(session.access_token)

        result = (
            client.table("profiles")
            .select(
                "id,email,username,role,is_active,validation_status,"
                "full_name,phone,email_confirmed_at"
            )
            .eq("id", user.id)
            .maybe_single()
            .execute()
        )
        profile = result.data if result is not None else None

        if not profile or not profile.get("is_active"):
            clear_login()
            return None

        role = profile.get("role")
        if role not in {"admin", "vendeur", "client"}:
            clear_login()
            return None

        if role == "client":
            confirmed = (
                    getattr(user, "email_confirmed_at", None)
                    or profile.get("email_confirmed_at")
            )
            if not confirmed or profile.get("validation_status") != "approved":
                clear_login()
                return None

        if required_role and role != required_role:
            return None

        st.session_state["user_email"] = getattr(user, "email", "") or ""
        st.session_state["user_role"] = role
        return client, user, profile

    except Exception:
        # JWT expiré ou invalide, réseau coupé, compte désactivé : session fermée.
        clear_login()
        return None


def require_context(role=None):
    """Arrête la page si la session est invalide ou si le rôle ne correspond pas."""
    context = get_context(required_role=role)

    if context is None:
        st.error("Session expirée, compte inactif ou accès refusé. Reconnecte-toi.")
        st.stop()

    return context

st.success("🕺  ⁉️ Parcourez les films via le bouton 👉🏻 « A l'affiche 📜 » à votre gauche, puis créez un compte pour réserver votre séance. 📽️")


    return context
