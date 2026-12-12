# admin.py
# Je construis la vue réservée à l'administrateur pour activer ou désactiver les comptes utilisateurs.

import streamlit as st

def render_admin_page(supabase):
    """Interface administration des profils utilisateurs."""
    st.header("⚙️ Espace Administration - Gestion des Profils")
    
    profiles = supabase.table("profiles").select("id, email, full_name, role, is_active, created_at").execute().data or []
    st.dataframe(profiles, use_container_width=True)
    
    st.subheader("Modifier l'accès d'un compte")
    user_target = st.text_input("ID de l'utilisateur à modifier", key="admin_target")
    
    col1, col2 = st.columns(2)
    if col1.button("Activer le compte"):
        if user_target:
            supabase.table("profiles").update({"is_active": True}).eq("id", user_target).execute()
            st.success("Compte activé.")
            st.rerun()
            
    if col2.button("Désactiver le compte"):
        if user_target:
            supabase.table("profiles").update({"is_active": False}).eq("id", user_target).execute()
            st.warning("Compte désactivé.")
            st.rerun()
