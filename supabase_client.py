# supabase_client.py
# Je gère ici la connexion unique et centralisée à notre projet Supabase.
# Raison : st.cache_resource garantit qu'une seule instance du client est créée et réutilisée.

# supabase_client.py
import os
import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

# Charge le fichier .env en local (ignoré automatiquement sur Streamlit Cloud)
load_dotenv()


def _get_config(name: str, fallback_name: str = None) -> str:
    """
    Lit une variable depuis st.secrets, puis depuis l'environnement système (.env).
    """
    value = None
    
    # 1. Tentative dans st.secrets (Streamlit Cloud)
    try:
        value = st.secrets.get(name)
        if not value and fallback_name:
            value = st.secrets.get(fallback_name)
    except Exception:
        value = None

    # 2. Tentative dans os.environ (.env local)
    if not value:
        value = os.environ.get(name)
    if not value and fallback_name:
        value = os.environ.get(fallback_name)

    # 3. Validation
    if not value or not str(value).strip():
        req_keys = f"'{name}'" + (f" ou '{fallback_name}'" if fallback_name else "")
        raise RuntimeError(f"Configuration manquante : {req_keys}")

    return str(value).strip()


def new_supabase_client() -> Client:
    """
    Crée une nouvelle instance du client Supabase à chaque appel.
    Ne PAS mettre en cache avec @st.cache_resource pour éviter la fuite
    de jetons JWT entre les différentes sessions utilisateurs Streamlit.
    """
    url = _get_config("SUPABASE_URL")
    # Gestion souple du nom de la clé (PUBLISHABLE_KEY ou ANON_KEY/KEY)
    key = _get_config("SUPABASE_PUBLISHABLE_KEY", fallback_name="SUPABASE_KEY")

    if not url.startswith("https://"):
        raise ValueError(f"L'URL Supabase doit commencer par 'https://' : {url}")

    return create_client(url, key)
