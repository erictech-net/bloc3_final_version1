# registre.py
# Je gère le formulaire d'inscription des nouveaux clients.

import streamlit as st

def afficher_formulaire_inscription(supabase):
    """Affiche le formulaire de création de compte client."""
    st.subheader("📝 Créer un compte client")
    with st.form("form_registre"):
        nom = st.text_input("Nom complet")
        email = st.text_input("Adresse Email")
        password = st.text_input("Mot de passe (8+ caractères)", type="password")
        
        if st.form_submit_button("S'inscrire"):
            if len(password) < 8:
                st.error("Le mot de passe doit contenir au moins 8 caractères.")
                return
            try:
                # Inscription dans Supabase Auth (le trigger SQL crée le profil avec rôle 'client')
                res = supabase.auth.sign_up({
                    "email": email,
                    "password": password,
                    "options": {"data": {"full_name": nom}}
                })
                if res.user:
                    st.success("Compte créé avec succès ! Vous pouvez maintenant vous connecter.")
            except Exception as e:
                st.error(f"Erreur lors de l'inscription : {str(e)}")
