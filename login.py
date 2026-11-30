import streamlit as st

from supabase_client import (
    clear_login,
    get_context,
    new_supabase_client,
    save_session,
)


def render():
    st.title("🔐 Connexion")
    st.write("Accède à ton espace cinéma.")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button(
            "Se connecter",
            use_container_width=True,
        )

    if not submitted:
        return

    email = email.strip().lower()
    if not email or not password:
        st.error("Saisis ton email et ton mot de passe.")
        return

    try:
        client = new_supabase_client()
        response = client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )

        if not response.session or not response.user:
            st.error("Connexion impossible. Vérifie tes identifiants.")
            return

        save_session(response.session)

        if get_context() is None:
            clear_login()
            st.error(
                "Profil non disponible, compte inactif ou email non confirmé. "
                "Confirme l’adresse email avant de te connecter."
            )
            return

        st.rerun()

    except Exception:
        clear_login()
        st.error("Connexion impossible. Vérifie tes identifiants et réessaie.")
