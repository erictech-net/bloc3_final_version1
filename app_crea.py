# Bibliothèque standard (si nécessaire dans app_crea.py)
# from datetime import datetime
# Bibliothèques externes
import streamlit as st

# Modules du projet
import admin
import catalogue
import page_client
import connexion_base
import registre
import vendeur

from supabase_client import (
    get_context,
    new_supabase_client,
    clear_login,
)
from theme import apply_theme


# Noms des pages (une seule source pour éviter les fautes de frappe)
AFFICHE = "À l’affiche"
RESERVER = "Réserver"
ADMIN = "Administration"
VENDEUR = "Espace vendeur"
MES_RESERVATIONS = "Mes réservations"
SE_CONNECTER = "Se connecter"
CREER_COMPTE = "Créer un compte"


# 1. Configuration de la page : doit être la PREMIÈRE commande Streamlit
st.set_page_config(
    page_title="CINÉCREA 🗼",
    page_icon="🎬",
    layout="wide",
)

# 2. Thème
apply_theme()

st.markdown("""
<style>
.bottom-page {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-top: 48px;
    padding: 16px 0;
    border-top: 1px solid #ECCB80;
    color: #FFFDF7;
    font-size: 13px;
}
.bottom-page strong { color: #ECCB80; font-weight: 600; }
.bottom-page span { color: #E0D8E9; }
.bottom-page .socials { display: flex; gap: 16px; }
.bottom-page .socials a {
    color: #FFFDF7;
    text-decoration: none;
    transition: color 0.2s ease;
}
.bottom-page .socials a:hover { color: #ECCB80; }

@media (max-width: 600px) {
    .bottom-page { flex-wrap: wrap; }
    .bottom-page span { order: 3; width: 100%; }
}
</style>
""", unsafe_allow_html=True)


# 3. En-tête
st.markdown("""
<div class="top-page">
    <div>
        <h1>🎬 Cinéma<span>.</span></h1>
        <p>Votre prochaine séance commence ici.</p>
    </div>
    <div class="beta">VERSION BÊTA</div>
</div>
""", unsafe_allow_html=True)

st.write("***")

st.write(
    "CINECRÉA 🕺, un espace cinéma qui vous appartient, votre rendez-vous "
    "avec les histoires. Installez-vous, laissez-vous porter par l'écran "
    "et retrouvez la magie du grand écran."
)
st.header("Welcome to cinécréa")

# Message affiché après un st.rerun()
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


# ---------------------------------------------------------
# Fonction de réservation (page « Réserver »)
# ---------------------------------------------------------
def afficher_reservation(db):
    st.title("🎟️ Réservation")

    film = st.session_state.get("film_a_reserver")

    if film is None:
        st.warning("Choisissez d’abord un film dans la section « À l’affiche ».")
        return

    st.subheader(film.get("titre", "Film sans titre"))
    st.write(film.get("description") or "Résumé à venir.")
    st.divider()

    with st.form("formulaire_reservation"):
        nombre_places = st.number_input(
            "Nombre de places",
            min_value=1,
            max_value=20,
            value=1,
            step=1,
        )
        envoyer = st.form_submit_button("Confirmer la réservation")

    if envoyer:
        st.success(
            f"Réservation enregistrée pour {film.get('titre', 'ce film')} "
            f"({nombre_places} place(s))."
        )
        # À compléter : enregistrement avec db, selon votre schéma.


# ---------------------------------------------------------
# Connexion et navigation
# ---------------------------------------------------------
ctx = get_context()

if ctx is None:
    # Visiteur non connecté
    if "choix" not in st.session_state:
        st.session_state.choix = AFFICHE

    with st.sidebar:
        st.title("🎬 Cinéma 🗼")
        st.caption("Votre prochaine séance commence ici 🕺 📽️")
        st.divider()

        if st.button("🎞️ À l’affiche", use_container_width=True):
            st.session_state.choix = AFFICHE

        if st.button("🔐 Se connecter", use_container_width=True):
            st.session_state.choix = SE_CONNECTER

        if st.button("👤 Créer un compte", use_container_width=True):
            st.session_state.choix = CREER_COMPTE

    page = st.session_state.choix
    db = new_supabase_client()

else:
    # Utilisateur connecté
    client, user, profile = ctx
    role = profile.get("role")

    if role not in {"admin", "vendeur", "client"}:
        st.error("Rôle utilisateur invalide ou non autorisé.")
        st.stop()

    st.sidebar.write(f"Connecté : {st.session_state.get('user_email', '')}")
    st.sidebar.caption(f"Rôle : {role}")

    if st.sidebar.button("Se déconnecter"):
        try:
            client.auth.sign_out()
        except Exception:
            pass
        clear_login()
        st.session_state["flash"] = "Vous êtes déconnecté."
        st.rerun()

    if role == "admin":
        pages = [ADMIN, AFFICHE]
    elif role == "vendeur":
        pages = [VENDEUR, AFFICHE, RESERVER]
    else:
        pages = [AFFICHE, MES_RESERVATIONS, RESERVER]

    page = st.sidebar.radio(
        "Navigation",
        pages,
        key="navigation_connectee",
    )
    db = client


# ---------------------------------------------------------
# Affichage de la page choisie (un seul dispatch)

# ---------------------------------------------------------
# Affichage de la page choisie (un seul dispatch)
# ---------------------------------------------------------
if page == ADMIN:
    admin.render()

elif page == VENDEUR:
    vendeur.render()

elif page == MES_RESERVATIONS:
    page_client.render()

elif page == AFFICHE:
    catalogue.afficher_catalogue(db)

elif page == RESERVER:
    afficher_reservation(db)

elif page == SE_CONNECTER:
    connexion_base.render()

elif page == CREER_COMPTE:
    registre.render()


# ---------------------------------------------------------
# Pied de page
# ---------------------------------------------------------
st.markdown("""
<footer class="bottom-page">
    <strong>Projet académique</strong>
    <span>En cours de test · Version bêta · Usage pédagogique</span>
    <div class="socials">
        <a href="#" aria-label="Instagram">Instagram</a>
        <a href="#" aria-label="Facebook">Facebook</a>
        <a href="#" aria-label="LinkedIn">LinkedIn</a>
    </div>
</footer>
""", unsafe_allow_html=True)

## ---------------------------------------------------------
# Affichage de la page choisie (un seul dispatch)
# ---------------------------------------------------------
if page == ADMIN:
    admin.render()

elif page == VENDEUR:
    vendeur.render()

elif page == MES_RESERVATIONS:
    page_client.render()

elif page == AFFICHE:
    catalogue.afficher_catalogue(db)

elif page == RESERVER:
    afficher_reservation(db)

elif page == SE_CONNECTER:
    connexion_base.render()

elif page == CREER_COMPTE:
    registre.render()


# ---------------------------------------------------------
# Pied de page
# ---------------------------------------------------------
st.markdown("""
<footer class="bottom-page">
    <strong>Projet académique</strong>
    <span>En cours de test · Version bêta · Usage pédagogique</span>
    <div class="socials">
        <a href="#" aria-label="Instagram">Instagram</a>
        <a href="#" aria-label="Facebook">Facebook</a>
        <a href="#" aria-label="LinkedIn">LinkedIn</a>
    </div>
</footer>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# Pied de page
# ---------------------------------------------------------
st.markdown("""
<footer class="bottom-page">
    <strong>Projet académique</strong>
    <span>En cours de test · Version bêta · Usage pédagogique</span>
    <div class="socials">
        <a href="#" aria-label="Instagram">Instagram</a>
        <a href="#" aria-label="Facebook">Facebook</a>
        <a href="#" aria-label="LinkedIn">LinkedIn</a>
    </div>
</footer>
""", unsafe_allow_html=True)
        
st.success("🕺  ⁉️ Votre prochaine séance de cinéma commence ici ! 🎬 Cliquez sur 👉🏻 « À l'affiche en haut 📜 » à gauche, ou sur la flèche sur votre téléphone, pour parcourir tous les films. Ensuite, créez votre compte et réservez votre place avant que les meilleures séances ne se remplissent ! 📽️")

st.divider()
st.markdown(
    "<div style='background: linear-gradient(90deg, #0a3d2e, #4a148c); padding: 10px; border-radius: 8px; text-align: center;'>\n"
    "    <p style='color: white; margin: 0; font-weight: bold;'>CinéCréa © 2026  ✨  Conçu pour des publics spécifiques, en nombre restreint. — Tous droits réservés</p>\n"
    "    <p style='color: white; margin: 5px 0 0 0; font-size: 0.85em; opacity: 0.9;'>Projet académique issu de cours de développement.</p>\n"
    "</div>",
    unsafe_allow_html=True

   # def main() -> None:
    #apply_theme()
)
