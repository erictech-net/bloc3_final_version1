Ce site CineCréa permet de gerer la reservation, creation de compte, delivrance des tickets, et la gestion des roles, telque admin, vendeur, client avec une vigilence sur la securité (JWT...)

1. Côté FastAPI (Backend sécurisé)
Le backend doit avoir accès à la SERVICE_ROLE_KEY pour faire des opérations administratives sur Supabase (bypass RLS), mais pour l'instant le fasapi fera l'ojet d'une prochaine étape du develippement.

# app_cinecrea.py (FastAPI)
# app.py (Streamlit)

import os
import requests
from dotenv import load_dotenv

load_dotenv()

⚠️ Règles de sécurité essentielles
1. .gitignore obligatoire : Ajoutez toujours .env dans mon .gitignore
gitignore
Copier
.env
.env.local
__pycache__/
*.pyc
  .secret.toml

2. Variables Streamlit : Dans Streamlit Cloud, dans Settings → Secrets et  je colle mes variables au format TOML ou j'utilise st.secrets["SUPABASE_URL"]
