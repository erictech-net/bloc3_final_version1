import streamlit as st
import catalogue

from supabase_client import new_supabase_client


# Initialisation de la page (doit être la première commande Streamlit)
st.set_page_config(
    page_title="Cinéma",
    page_icon="🎬",
    layout="wide",
)


# Initialisation de la session
if "page_active" not in st.session_state:
    st.session_state["page_active"] = "À l’affiche"


# Connexion à Supabase (créée une seule fois, pas à chaque interaction)
#@st.cache_resource
def get_db():
    return new_supabase_client()


db = get_db()


# Menu latéral
with st.sidebar:
    st.title("🎬 Cinéma 🗼")
    st.caption("Votre prochaine séance commence ici 🕺📽️")
    st.divider()

    boutons = {
        "🎞️ À l’affiche": "À l’affiche",
        "🔐 Se connecter": "Se connecter",
        "👤 Créer un compte": "Créer un compte",
        "🎟️ Réserver": "Réserver",
    }

    for libelle, page in boutons.items():
        if st.button(libelle, use_container_width=True, key=f"nav_{page}"):
            st.session_state["page_active"] = page


# Affichage de la page choisie
page_active = st.session_state["page_active"]

if page_active == "À l’affiche":
    catalogue.afficher_catalogue(db)

elif page_active == "Réserver":
    st.title("🎟️ Réservation")

    film = st.session_state.get("film_a_reserver")

    if film is None:
        st.warning("Veuillez d’abord choisir un film dans le catalogue.")
    else:
        st.subheader(film.get("titre", "Film sans titre"))
        st.write(film.get("description") or "Résumé à venir.")

        st.divider()

        with st.form("formulaire_reservation"):
            nom = st.text_input("Votre nom")
            email = st.text_input("Votre adresse e-mail")
            nombre_places = st.number_input(
                "Nombre de places",
                min_value=1,
                max_value=20,
                value=1,
                step=1,
            )
            envoyer = st.form_submit_button("Confirmer la réservation")

        if envoyer:
            if not nom.strip() or "@" not in email:
                st.error("Veuillez saisir un nom et une adresse e-mail valide.")
            else:
                st.success(
                    f"Réservation enregistrée pour {film.get('titre')} "
                    f"({nombre_places} place(s))."
                )
                # À compléter : enregistrement dans Supabase, par exemple
                # db.table("reservations").insert({...}).execute()

elif page_active == "Se connecter":
    st.title("🔐 Se connecter")
    st.info("Votre formulaire de connexion doit être affiché ici.")

elif page_active == "Créer un compte":
    st.title("👤 Créer un compte")
    st.info("Votre formulaire de création de compte doit être affiché ici.")
