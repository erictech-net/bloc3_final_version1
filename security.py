# security.py
import streamlit as st

def get_current_user_role(supabase_client) -> str:
    """
    Retourne le rôle de l'utilisateur connecté.
    Ne fait aucune requête BDD si l'utilisateur est anonyme (visiteur).
    """
    user = st.session_state.get("user")
    
    # Garde-fou immédiat : si pas d'utilisateur en session, inutile de requêter Supabase
    if not user or not hasattr(user, "id"):
        return "visiteur"
        
    try:
        res = supabase_client.table("profiles").select("role").eq("id", user.id).single().execute()
        return res.data.get("role", "client") if res.data else "client"
    except Exception:
        return "client"
