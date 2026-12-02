from datetime import datetime, timezone

import streamlit as st
from supabase import create_client
from theme import apply_theme
#from pages import rgpd_consentement

st.set_page_config(
    page_title="CinéCréa & séances",
    page_icon="🎬",
    layout="wide",
)
apply_theme()
st.header(" Séance en 3 clic 🕺 ")

# 3. EN-TÊTE PROFESSIONNEL
st.title("CinéCréa & séances")
st.header("BIENVENUE DANS VOTRE ESPACE CINÉMA")
st.markdown("_Projet académique en cours de développement (Version Bêta)_")

# --- Mon pied de page
st.divider()
st.markdown("""
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
        <strong>CinéCréa</strong> : Des films, des séances et de bons moments à partager. · À bientôt dans nos salles 🍿<br><br>
        <em>Ce site est un projet académique issu de cours de développement. Tous droits réservés.</em>
    </div>
""", unsafe_allow_html=True)



# Ensuite, mon menu et le rendu de la page sélectionnée

def get_supabase():
    # Client distinct par session Streamlit, je dois jamais partager entre visiteurs.
    if "supabase_client" not in st.session_state:
        st.session_state.supabase_client = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_PUBLISHABLE_KEY"],
        )
    return st.session_state.supabase_client


def clear_login():
    st.session_state.pop("user", None)
    st.session_state.pop("profile", None)
    st.session_state.pop("supabase_client", None)


def get_room_name(session):
    room = session.get("salles") or {}
    if isinstance(room, list):
        room = room[0] if room else {}
    return room.get("nom", "Salle")


def format_session(session):
    raw = session["date_heure"].replace("Z", "+00:00")
    local_dt = datetime.fromisoformat(raw).astimezone()
    return (
        f"{local_dt:%d/%m/%Y à %H:%M} — "
        f"{get_room_name(session)} — "
        f"{session['prix']} €"
    )


sb = get_supabase()


# -------------------------------------------------------------------
# Connexion / inscription publiques
# -------------------------------------------------------------------

with st.sidebar:
    st.header("Compte")

    if "user" in st.session_state:
        user = st.session_state.user
        st.write(f"Connecté : **{user['email']}**")

        if st.button("Se déconnecter", use_container_width=True):
            try:
                sb.auth.sign_out()
            finally:
                clear_login()
                st.rerun()

    else:
        login_tab, signup_tab = st.tabs(["Connexion", "Créer un compte"])

        with login_tab:
            with st.form("login_form"):
                login_email = st.text_input("Email", key="login_email")
                login_password = st.text_input(
                    "Mot de passe",
                    type="password",
                    key="login_password",
                )
                login_submit = st.form_submit_button(
                    "Se connecter",
                    use_container_width=True,
                )

            if login_submit:
                try:
                    result = sb.auth.sign_in_with_password(
                        {
                            "email": login_email.strip().lower(),
                            "password": login_password,
                        }
                    )

                    if result.user is None or result.session is None:
                        st.error("Connexion impossible.")
                    else:
                        st.session_state.user = {
                            "id": result.user.id,
                            "email": result.user.email,
                        }
                        st.rerun()

                except Exception:
                    st.error("Connexion impossible. Vérifie l’email et le mot de passe.")

        with signup_tab:
            with st.form("signup_form"):
                signup_name = st.text_input("Nom")
                signup_phone = st.text_input("Téléphone (facultatif)")
                signup_email = st.text_input("Email", key="signup_email")
                signup_password = st.text_input(
                    "Mot de passe",
                    type="password",
                    key="signup_password",
                )
                signup_password_confirm = st.text_input(
                    "Confirmer le mot de passe",
                    type="password",
                )
                signup_submit = st.form_submit_button(
                    "Créer mon compte client",
                    use_container_width=True,
                )

            if signup_submit:
                name = signup_name.strip()
                email = signup_email.strip().lower()

                if not name:
                    st.error("Saisis ton nom.")
                elif signup_password != signup_password_confirm:
                    st.error("Les mots de passe ne correspondent pas.")
                elif len(signup_password) < 8:
                    st.error("Le mot de passe doit contenir au moins 8 caractères.")
                else:
                    try:
                        result = sb.auth.sign_up(
                            {
                                "email": email,
                                "password": signup_password,
                                "options": {
                                    "data": {
                                        # Requis par le déclencheur de la base
                                        # pour créer un profil client.
                                        "signup_source": "streamlit_client",
                                        "full_name": name,
                                        "phone": signup_phone.strip() or None,
                                    }
                                },
                            }
                        )

                        if result.session and result.user:
                            st.session_state.user = {
                                "id": result.user.id,
                                "email": result.user.email,
                            }
                            st.success("Compte créé. Vérifie son état avant de réserver.")
                            st.rerun()
                        else:
                            st.success(
                                "Compte créé. Confirme ton adresse email avec le lien "
                                "reçu ; ton profil client sera ensuite activé."
                            )

                    except Exception:
                        st.error(
                            "Inscription impossible. Vérifie l’email ou réessaie plus tard."
                        )


# -------------------------------------------------------------------
# Profil connecté : le serveur et la RPC restent l'autorité.
# Les politiques RLS limitent cette lecture au profil de l'utilisateur.
# -------------------------------------------------------------------

profile = None
user = st.session_state.get("user")

if user:
    try:
        profile_response = (
            sb.table("profiles")
            .select("role,is_active,validation_status,username,full_name")
            .eq("id", user["id"])
            .limit(1)
            .execute()
        )
        profile_rows = profile_response.data or []
        profile = profile_rows[0] if profile_rows else None
        st.session_state.profile = profile
    except Exception:
        st.warning("Impossible de charger le profil associé à ce compte.")


# -------------------------------------------------------------------
# Catalogue public : grille de tous les films publiés, sans limite à 1.
# RLS masque déjà les films non publiés.
# -------------------------------------------------------------------

try:
    films_response = (
        sb.table("films")
        .select("id,titre,genre,poster_url,description,note")
        .eq("published", True)
        .order("titre")
        .execute()
    )
    films = films_response.data or []
except Exception:
    st.error("Impossible de charger les films.")
    st.stop()


st.subheader(f"Films à l’affiche ({len(films)})")

if not films:
    st.info("Aucun film publié pour le moment.")
    st.stop()


# Sélectionner un film dans la grille pour afficher ses séances.
if "selected_film_id" not in st.session_state:
    st.session_state.selected_film_id = films[0]["id"]

published_ids = {film["id"] for film in films}
if st.session_state.selected_film_id not in published_ids:
    st.session_state.selected_film_id = films[0]["id"]


for start in range(0, len(films), 3):
    columns = st.columns(3)

    for column, film in zip(columns, films[start : start + 3]):
        with column:
            if film.get("poster_url"):
                try:
                    st.image(film["poster_url"], use_container_width=True)
                except Exception:
                    st.caption("Affiche indisponible")

            st.markdown(f"### {film['titre']}")

            details = []
            if film.get("genre"):
                details.append(film["genre"])
            if film.get("note") is not None:
                details.append(f"Note {film['note']}/10")
            if details:
                st.caption(" · ".join(details))

            if film.get("description"):
                st.write(film["description"])

            if st.button(
                "Voir les séances",
                key=f"choose_film_{film['id']}",
                use_container_width=True,
            ):
                st.session_state.selected_film_id = film["id"]
                st.rerun()


selected_film = next(
    film
    for film in films
    if film["id"] == st.session_state.selected_film_id
)

st.divider()
st.subheader(f"Séances — {selected_film['titre']}")


# -------------------------------------------------------------------
# Séances futures du film sélectionné
# -------------------------------------------------------------------

try:
    sessions_response = (
        sb.table("seances")
        .select("id,date_heure,prix,salles(nom)")
        .eq("film_id", selected_film["id"])
        .gt("date_heure", datetime.now(timezone.utc).isoformat())
        .order("date_heure")
        .execute()
    )
    sessions = sessions_response.data or []
except Exception:
    st.error("Impossible de charger les séances.")
    st.stop()


if not sessions:
    st.info("Aucune séance future pour ce film.")
else:
    for session in sessions:
        st.write(f"**{format_session(session)}**")

    st.markdown("#### Réserver")

    if not user:
        st.info(
            "La réservation est ouverte aux clients inscrits. "
            "Connecte-toi ou crée un compte dans le panneau à gauche."
        )

    elif profile is None:
        st.warning("Le profil de ce compte n’est pas encore disponible.")

    elif profile.get("role") == "admin":
        st.info(
            "Ce compte est administrateur. Il peut consulter les réservations "
            "dans le tableau de bord admin, mais la réservation est réservée "
            "aux profils client."
        )

    elif (
        profile.get("role") != "client"
        or profile.get("is_active") is not True
        or profile.get("validation_status") != "approved"
    ):
        st.warning(
            "Le compte client doit être activé et approuvé. "
            "Après inscription, confirme l’adresse email reçue."
        )

    else:
        with st.form("booking_form"):
            chosen_session = st.selectbox(
                "Choisis une séance",
                sessions,
                format_func=format_session,
            )
            booking_submit = st.form_submit_button(
                "Réserver",
                use_container_width=True,
            )

        if booking_submit:
            try:
                result = (
                    sb.rpc(
                        "reserver_seance_dev",
                        {"p_seance_id": int(chosen_session["id"])},
                    )
                    .execute()
                )

                rows = result.data or []
                reservation = rows[0] if isinstance(rows, list) and rows else None

                if reservation:
                    st.success(
                        f"Réservation confirmée — "
                        f"n° {reservation['reservation_id']} — "
                        f"{reservation['total_price']} €"
                    )
                else:
                    st.error("La réservation n’a retourné aucun résultat.")

            except Exception as exc:
                st.error("La réservation a échoué.")
                with st.expander("Détail de l’erreur"):
                    st.code(str(exc))


# -------------------------------------------------------------------
# Historique client, limité par RLS à ses propres réservations
# -------------------------------------------------------------------

if user and profile and profile.get("role") == "client":
    st.divider()
    st.subheader("Mes réservations")

    try:
        history_response = (
            sb.table("reservations")
            .select("id,seance_id,client_name,total_price,status,created_at")
            .eq("client_id", user["id"])
            .order("created_at", desc=True)
            .limit(20)
            .execute()
        )
        history = history_response.data or []

        if not history:
            st.caption("Aucune réservation pour le moment.")
        else:
            for item in history:
                st.write(
                    f"**Réservation #{item['id']}** · "
                    f"Séance {item['seance_id']} · "
                    f"{item['status']} · {item['total_price']} € · "
                    f"{item['created_at']}"
                )

    except Exception:
        st.warning("Impossible de charger l’historique.")


# -------------------------------------------------------------------
# Tableau de bord admin : RLS autorise les administrateurs à lire
# l'ensemble des réservations.
# -------------------------------------------------------------------

if user and profile and profile.get("role") == "admin":
    st.divider()
    st.subheader("Administration — réservations")

    try:
        admin_response = (
            sb.table("reservations")
            .select(
                "id,client_name,client_id,seance_id,"
                "total_price,status,created_at"
            )
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )
        admin_reservations = admin_response.data or []

        if admin_reservations:
            st.dataframe(
                admin_reservations,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Aucune réservation enregistrée.")

    except Exception:
        st.error("Impossible de charger les réservations admin.")

st.markdown("""
    <style>
        /* Style du conteneur du footer */
        .footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            /* Dégradé de Vert Foncé (#0a3d2e) vers Violet Profond (#4a148c) */
            background: linear-gradient(90deg, #0a3d2e 0%, #4a148c 100%);
            color: #ffffff; /* Texte blanc pur */
            padding: 15px 0;
            text-align: center;
            z-index: 1000;
            box-shadow: 0 -2px 10px rgba(0,0,0,0.2); /* Légère ombre pour détacher du contenu */
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        /* Style des liens */
        .footer a {
            color: #ffffff;
            text-decoration: none;
            margin: 0 12px;
            font-weight: 600;
            opacity: 0.9;
            transition: opacity 0.3s ease;
        }
        
        /* Effet au survol des liens */
        .footer a:hover {
            opacity: 1;
            text-decoration: underline;
        }

        /* Séparateur entre les lignes du footer */
        .footer-sep {
            color: rgba(255, 255, 255, 0.5);
            margin: 0 8px;
        }

        /* Masquer le footer natif de Streamlit */
        .stApp > footer {
            visibility: hidden;
        }
        
        /* Espace en bas de page pour éviter que le contenu ne soit caché */
        .stApp > div:last-child {
            margin-bottom: 80px;
        }
    </style>

    <div class="footer">
        <!-- Ligne 1 : Navigation -->
        <a href="#">Accueil</a>
        <span class="footer-sep">•</span>
        <a href="#">Films</a>
        <span class="footer-sep">•</span>
        <a href="#">Espace Client</a>
        <span class="footer-sep">•</span>
        <a href="#">Contact</a>
        
        <br><br>

        <!-- Ligne 2 : Marque et Copyright -->
        <strong>CinéCréa</strong>
        <span class="footer-sep">|</span>
        Tous droits réservés © 2024
        
        <br><br>

        <!-- Ligne 3 : Mention Académique -->
        <em style="opacity: 0.85; font-size: 0.9em;">
            Projet académique issu de cours de développement.
        </em>
    </div>
""", unsafe_allow_html=True)

def main() -> None:




    apply_theme()
    #rgpd_consentement
