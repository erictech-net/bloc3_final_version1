import streamlit as st

from supabase_client import clear_login, get_context, new_supabase_client, save_session


def render():
    st.title("📝 Créer un compte client")
    st.write("L’inscription client est ouverte au public.")

    with st.form("register_form"):
        full_name = st.text_input("Nom complet")
        phone = st.text_input("Téléphone (facultatif)")
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        password_confirm = st.text_input("Confirmer le mot de passe", type="password")
        submitted = st.form_submit_button("Créer mon compte", use_container_width=True)

    if not submitted:
        return

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        st.error("Le nom, l’email et le mot de passe sont obligatoires.")
        return

    if password != password_confirm:
        st.error("Les mots de passe ne correspondent pas.")
        return

    if len(password) < 8:
        st.error("Le mot de passe doit contenir au moins 8 caractères.")
        return

    compte_connecte = False
    compte_cree = False

    try:
        client = new_supabase_client()
        response = client.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        # Le trigger existant crée un profil client à partir de cette valeur.
                        "signup_source": "streamlit_client",
                        "full_name": full_name,
                        "phone": phone.strip() or None,
                    }
                },
            }
        )

        if not response.user:
            st.error("La création du compte a échoué.")
            return

        compte_cree = True

        if response.session:
            save_session(response.session)
            compte_connecte = get_context() is not None
            if not compte_connecte:
                clear_login()

    except Exception:
        clear_login()
        st.error("Inscription impossible. Vérifie l’adresse email ou réessaie.")
        return

    if compte_cree and compte_connecte:
        st.session_state["flash"] = "Compte créé et connecté."
        st.rerun()

    if compte_cree:
        st.success(
            "Compte créé. Confirme ton adresse email avec le lien reçu. "
            "Le profil client sera activé après confirmation et validation."
        )

        st.error("Inscription impossible. Vérifie l’adresse email ou réessaie.")
