import streamlit as st
import catalogue

from supabase_client import new_supabase_client


# Initialisation de la page
st.set_page_config(
    page_title="Cinéma",
    page_icon="🎬",
    layout="wide",
)


# Initialisation de la session
if "page_active" not in st.session_state:
    st.session_state["page_active"] = "À l’affiche"


# Connexion à Supabase
db = new_supabase_client()


# Menu latéral
with st.sidebar:
    st.title("🎬 Cinéma 🗼")
    st.caption("Votre prochaine séance commence ici 🕺📽️")
    st.divider()

    if st.button("🎞️ À l’affiche", use_container_width=True):
        st.session_state["page_active"] = "À l’affiche"
        st.rerun()

    if st.button("🔐 Se connecter", use_container_width=True):
        st.session_state["page_active"] = "Se connecter"
        st.rerun()

    if st.button("👤 Créer un compte", use_container_width=True):
        st.session_state["page_active"] = "Créer un compte"
        st.rerun()

    if st.button("🎟️ Réserver", use_container_width=True):
        st.session_state["page_active"] = "Réserver"
        st.rerun()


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
                if not nom or not email:
                    st.error("Veuillez remplir votre nom et votre adresse e-mail.")
                else:
                    st.success(
                        f"Réservation enregistrée pour {film.get('titre')}."
                    )

elif page_active == "Se connecter":
    st.title("🔐 Se connecter")
    st.info("Votre formulaire de connexion doit être affiché ici.")

elif page_active == "Créer un compte":
    st.title("👤 Créer un compte")
    st.info("Votre formulaire de création de compte doit être affiché ici.")
