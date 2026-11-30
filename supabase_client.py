import streamlit as st
from supabase import create_client


def new_supabase_client():
    url = st.secrets["SUPABASE_URL"].strip()
    anon_key = st.secrets["SUPABASE_ANON_KEY"].strip()

    if not url.startswith("https://"):
        raise RuntimeError("SUPABASE_URL doit utiliser HTTPS.")

    if not anon_key:
        raise RuntimeError("La clé anon Supabase est manquante.")

    return create_client(url, anon_key)


def clear_login():
    for key in ("access_token", "refresh_token", "user_email", "user_role"):
        st.session_state.pop(key, None)


def save_session(session):
    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token


def get_context(required_role=None):
    """Vérifie la session auprès de Supabase et retourne (client, user, profile)."""
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")

    if not access_token or not refresh_token:
        return None

    try:
        client = new_supabase_client()

        # Le SDK peut renouveler la session si nécessaire.
        client.auth.set_session(access_token, refresh_token)
        auth_session = client.auth.get_session()

        if auth_session is None or not auth_session.access_token:
            clear_login()
            return None

        save_session(auth_session)
        access_token = auth_session.access_token

        # Validation du JWT par Supabase Auth, puis Bearer JWT pour PostgREST.
        auth_response = client.auth.get_user(access_token)
        user = auth_response.user

        if user is None:
            clear_login()
            return None

        client.postgrest.auth(access_token)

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
        profile = result.data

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
        # Un JWT expiré, révoqué, invalide ou un compte désactivé ferme la session.
        clear_login()
        return None


def require_context(role=None):
    context = get_context(required_role=role)

    if context is None:
        st.error("Session expirée, compte inactif ou accès refusé. Reconnecte-toi.")
        st.stop()

    return context
