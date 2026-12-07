# Gestion de roles, securité JWT

import streamlit as st
import logging
import os
import admin
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()  # Développement local uniquement. En production : st.secrets ou variables d'environnement.

#@st.cache_resource


logger = logging.getLogger(__name__)

ALLOWED_ROLES = {"admin", "vendeur", "client"}
PROFILE_COLUMNS = (
    "id,email,username,role,is_active,validation_status,"
    "full_name,phone,email_confirmed_at"
)


def _get_config(name: str) -> str:
    """Lit une variable depuis st.secrets, puis depuis l'environnement."""
    value = None
    try:
        value = st.secrets.get(name)
    except Exception:
        value = None
    if not value:
        value = os.environ.get(name)
    if not value or not str(value).strip():
        raise RuntimeError(f"Configuration manquante : {name}")
    return str(value).strip()


def new_supabase_client() -> Client:
    """
    Crée un client Supabase NEUF à chaque appel, avec la clé publishable.
    Ne pas le mettre en cache : postgrest.auth() modifie l'objet et
    fuirait le jeton d'un utilisateur vers les autres sessions.
    La sécurité repose sur les politiques RLS côté base.
    """
    url = _get_config("SUPABASE_URL")
    key = _get_config("SUPABASE_PUBLISHABLE_KEY")
    if not url.startswith("https://"):
        raise RuntimeError("SUPABASE_URL doit utiliser HTTPS.")
    return create_client(url, key)


def clear_login() -> None:
    """Supprime la session locale de Streamlit."""
    for key in ("access_token", "refresh_token", "user_email", "user_role"):
        st.session_state.pop(key, None)


def save_session(session) -> None:
    """Mémorise les jetons dans st.session_state (propre à chaque navigateur)."""
    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token


def sign_in(email: str, password: str) -> bool:
    """Connecte l'utilisateur. Retourne False sans détail sur l'erreur."""
    try:
        client = new_supabase_client()
        response = client.auth.sign_in_with_password(
            {"email": email.strip(), "password": password}
        )
        if response.session is None:
            return False
        save_session(response.session)
        return True
    except Exception:
        logger.warning("Échec de connexion", exc_info=True)
        return False


def sign_out() -> None:
    """Ferme la session côté Supabase puis localement."""
    context = get_context()
    if context is not None:
        try:
            context[0].auth.sign_out()
        except Exception:
            logger.warning("Échec de la déconnexion côté Supabase", exc_info=True)
    clear_login()


def get_context():
    """Valide la session courante. Retourne (client, user, profile) ou None."""
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")
    if not access_token or not refresh_token:
        return None

    try:
        client = new_supabase_client()

        # set_session renouvelle le jeton si nécessaire.
        session = client.auth.set_session(access_token, refresh_token).session
        if session is None or not session.access_token:
            clear_login()
            return None
        save_session(session)

        # Validation du JWT auprès de Supabase Auth.
        user = client.auth.get_user(session.access_token).user
        if user is None:
            clear_login()
            return None

        # PostgREST reçoit le JWT : la RLS s'applique à cet utilisateur.
        client.postgrest.auth(session.access_token)

        result = (
            client.table("profiles")
            .select(PROFILE_COLUMNS)
            .eq("id", user.id)
            .maybe_single()
            .execute()
        )
        profile = result.data if result is not None else None

        if not profile or not profile.get("is_active"):
            clear_login()
            return None

        role = profile.get("role")
        if role not in ALLOWED_ROLES:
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

        st.session_state["user_email"] = getattr(user, "email", "") or ""
        st.session_state["user_role"] = role
        return client, user, profile

    except Exception:
        # JWT expiré ou invalide, réseau coupé, etc. : session fermée.
        logger.warning("Échec de la validation de session", exc_info=True)
        clear_login()
        return None


def require_context(role=None):
    """Arrête la page si la session est invalide ou si le rôle ne correspond pas."""
    context = get_context()

    if context is None:
        st.error("Session expirée ou compte inactif. Reconnecte-toi.")
        st.stop()

    _, _, profile = context
    if role and profile.get("role") != role:
        st.error("Accès refusé : droits insuffisants.")
        st.stop()

    return context

    return context
