# connexion_base.py
# Je centralise la connexion des utilisateurs existants et la récupération de leur rôle en base de données.

import streamlit as st

def se_connecter_utilisateur(supabase, email: str, password: str):
    """
    Authentifie l'utilisateur via Supabase Auth et stocke la session JWT.
    """
    try:
        res = supabase.auth.sign_in_with_password({"email": email, "password": password})
        user = res.user
        
        # Récupération du rôle dans la table profiles
        profile = supabase.table("profiles").select("role, is_active").eq("id", user.id).single().execute()
        
        if profile.data and not profile.data.get("is_active"):
            return False, "Ce compte a été désactivé par un administrateur.", None, "visiteur"
            
        role = profile.data.get("role", "client") if profile.data else "client"
        return True, "Connexion réussie !", user, role
    except Exception as e:
        return False, f"Échec de connexion : {str(e)}", None, "visiteur"
