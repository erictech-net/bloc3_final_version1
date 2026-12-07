import streamlit as st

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


def render():
    st.title("🔐 Se connecter")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button("Se connecter", use_container_width=True)

    if not submitted:
        return

    email = email.strip().lower()

    if not email or not password:
        st.error("L’email et le mot de passe sont obligatoires.")
        return

    connexion_ok = False

    try:
        client = new_supabase_client()
        response = client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )

        if response.session is None:
            raise ValueError("Aucune session retournée.")

        save_session(response.session)
        connexion_ok = True

    except Exception:
        clear_login()
        st.error("Identifiants incorrects.")

    if connexion_ok:
        # get_context() applique les règles : compte actif, email confirmé, client approuvé.
        if get_context() is None:
            clear_login()
            st.error("Compte inactif, non confirmé ou non validé.")
            return

        st.session_state["flash"] = "Connexion réussie."
        st.rerun()

        clear_login()
        st.error("Connexion impossible. Vérifie tes identifiants et réessaie.")
