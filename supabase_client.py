# supabase_client.py
# Je gère ici la connexion unique et centralisée à notre projet Supabase.
# Raison : st.cache_resource garantit qu'une seule instance du client est créée et réutilisée.
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()  # Développement local uniquement. En production : st.secrets ou variables d'environnement.

#@st.cache_resource


logger = logging.getLogger(__name__)

ALLOWED_ROLES = {"admin", "vendeur", "client"}
PROFILE_COLUMNS = (
    "id,email,username,role,is_active,validation_status,"
    "full_name,phone,email_confirmed_at"
)


def _get_config(name: str) -> str:
    """Lit une variable depuis st.secrets, puis depuis l'environnement."""
    value = None
    try:
        value = st.secrets.get(name)
    except Exception:
        value = None
    if not value:
        value = os.environ.get(name)
    if not value or not str(value).strip():
        raise RuntimeError(f"Configuration manquante : {name}")
    return str(value).strip()


def new_supabase_client() -> Client:
    """
    Crée un client Supabase NEUF à chaque appel, avec la clé publishable.
    Ne pas le mettre en cache : postgrest.auth() modifie l'objet et
    fuirait le jeton d'un utilisateur vers les autres sessions.
    La sécurité repose sur les politiques RLS côté base.
    """
    url = _get_config("SUPABASE_URL")
    key = _get_config("SUPABASE_PUBLISHABLE_KEY")
    if not url.startswith("https://"):
        raise RuntimeError("SUPABASE_URL doit utiliser HTTPS.")
    return create_client(url, key)

