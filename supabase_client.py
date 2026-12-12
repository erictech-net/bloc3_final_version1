# supabase_client.py
# Je gère ici la connexion unique et centralisée à notre projet Supabase.
# Raison : st.cache_resource garantit qu'une seule instance du client est créée et réutilisée.
import os
import streamlit as st
from supabase import create_client, Client
def get_config(key: str):
    """Lit une valeur dans st.secrets (Streamlit Cloud) ou dans les variables d'environnement."""
    try:
        return st.secrets[key]
    except (KeyError, FileNotFoundError):
        return os.environ.get(key)

url = get_config("SUPABASE_URL")
key = get_config("SUPABASE_PUBLISHABLE_KEY")

@st.cache_resource
def get_supabase_client() -> Client:
    """
    J'initialise et mets en cache le client Supabase.
    Pourquoi : Évite de recréer les sockets réseau à chaque rechargement de Streamlit.
    """
    return create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)
