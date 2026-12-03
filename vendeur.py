from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo

import streamlit as st

from supabase_client import require_context


def _valider_film(titre, poster_url):
    """Retourne un message d'erreur, ou None si les données sont valides."""
    if not titre.strip():
        return "Le titre est obligatoire."
    if poster_url.strip() and not poster_url.strip().startswith("https://"):
        return "L’URL de l’affiche doit commencer par https://."
    return None


def _charger_films(client, vendeur_id):
    """Retourne les films du vendeur, ou None en cas d'erreur."""
    try:
        return (
                client.table("films")
                .select("id,titre,genre,poster_url,description,note,published")
                .eq("vendeur_id", vendeur_id)
                .order("titre")
                .execute()
                .data
                or []
        )
    except Exception as exc:
        st.error("Impossible de charger tes films.")
        st.caption(f"Détail technique : {exc}")
        return None


def _formulaire_ajout_film(client, vendeur_id):
    """Formulaire d'ajout d'un film. st.rerun() est hors du try."""
    with st.expander("Ajouter un film", expanded=False):
        with st.form("add_film"):
            titre = st.text_input("Titre")
            genre = st.text_input("Genre")
            poster_url = st.text_input("URL de l’affiche (facultatif)")
            description = st.text_area("Description")
            note = st.number_input(
                "Note sur 10",
                min_value=0.0,
                max_value=10.0,
                value=0.0,
                step=0.5,
            )
            published = st.checkbox("Publier dans le catalogue")
            submitted = st.form_submit_button("Ajouter le film")

    if not submitted:
        return

    erreur = _valider_film(titre, poster_url)
    if erreur:
        st.error(erreur)
        return

    try:
        (
            client.table("films")
            .insert(
                {
                    "titre": titre.strip(),
                    "genre": genre.strip() or None,
                    "poster_url": poster_url.strip() or None,
                    "description": description.strip() or None,
                    "note": note,
                    "published": published,
                    "vendeur_id": vendeur_id,
                }
            )
            .execute()
        )
    except Exception as exc:
        st.error("Impossible d’ajouter le film.")
        st.caption(f"Détail technique : {exc}")
        return

    st.session_state["flash"] = "Film ajouté."
    st.rerun()


def _afficher_film(client, vendeur_id, film):
    """Carte d'un film : affichage, modification et dépublication."""
    film_id = film["id"]

    with st.container(border=True):
        st.subheader(film["titre"])
        st.caption(
            f"{film.get('genre') or 'Genre non précisé'} · "
            f"Note : {film.get('note') or 0}/10 · "
            f"{'Publié' if film.get('published') else 'Brouillon'}"
        )
        st.text(film.get("description") or "")

        with st.expander("Modifier le film"):
            with st.form(f"edit_film_{film_id}"):
                titre_edit = st.text_input(
                    "Titre",
                    value=film["titre"],
                    key=f"title_{film_id}",
                )
                genre_edit = st.text_input(
                    "Genre",
                    value=film.get("genre") or "",
                    key=f"genre_{film_id}",
                )
                poster_edit = st.text_input(
                    "URL de l’affiche",
                    value=film.get("poster_url") or "",
                    key=f"poster_{film_id}",
                )
                description_edit = st.text_area(
                    "Description",
                    value=film.get("description") or "",
                    key=f"description_{film_id}",
                )
                published_edit = st.checkbox(
                    "Publié",
                    value=bool(film.get("published")),
                    key=f"published_{film_id}",
                )
                save = st.form_submit_button("Enregistrer")

            if save:
                erreur = _valider_film(titre_edit, poster_edit)
                if erreur:
                    st.error(erreur)
                else:
                    try:
                        (
                            client.table("films")
                            .update(
                                {
                                    "titre": titre_edit.strip(),
                                    "genre": genre_edit.strip() or None,
                                    "poster_url": poster_edit.strip() or None,
                                    "description": description_edit.strip() or None,
                                    "published": published_edit,
                                }
                            )
                            .eq("id", film_id)
                            .eq("vendeur_id", vendeur_id)
                            .execute()
                        )
                    except Exception as exc:
                        st.error("Impossible de modifier le film.")
                        st.caption(f"Détail technique : {exc}")
                    else:
                        st.session_state["flash"] = "Film mis à jour."
                        st.rerun()

        if film.get("published"):
            if st.button("Dépublier le film", key=f"unpublish_{film_id}"):
                try:
                    (
                        client.table("films")
                        .update({"published": False})
                        .eq("id", film_id)
                        .eq("vendeur_id", vendeur_id)
                        .execute()
                    )
                except Exception as exc:
                    st.error("Impossible de dépublier le film.")
                    st.caption(f"Détail technique : {exc}")
                else:
                    st.session_state["flash"] = (
                        "Film dépublié. Ses données sont conservées."
                    )
                    st.rerun()


def _formulaire_seance(client, vendeur_id, films):
    """Programme une séance pour un film du vendeur."""
    st.subheader("Programmer une séance")

    try:
        salles = (
                client.table("salles")
                .select("id,nom,capacite")
                .eq("active", True)
                .order("nom")
                .execute()
                .data
                or []
        )
    except Exception as exc:
        st.error("Impossible de charger les salles.")
        st.caption(f"Détail technique : {exc}")
        return

    if not salles:
        st.info("Aucune salle active n’est disponible.")
        return

    try:
        nom_fuseau = (
            st.secrets["APP_TIMEZONE"]
            if "APP_TIMEZONE" in st.secrets
            else "Europe/Paris"
        )
        fuseau_local = ZoneInfo(nom_fuseau)
    except Exception as exc:
        st.error("Fuseau horaire invalide dans la configuration.")
        st.caption(f"Détail technique : {exc}")
        return

    with st.form("add_screening"):
        film_choisi = st.selectbox(
            "Film",
            films,
            format_func=lambda film: film["titre"],
        )
        salle_choisie = st.selectbox(
            "Salle",
            salles,
            format_func=lambda salle: (
                f"{salle['nom']} : capacité {salle.get('capacite') or 'non définie'}"
            ),
        )
        date_seance = st.date_input("Date")
        heure_seance = st.time_input("Heure", value=time(hour=19, minute=0))
        prix = st.number_input(
            "Prix (€)",
            min_value=5.0,
            max_value=17.0,
            value=10.0,
            step=0.5,
        )
        creer = st.form_submit_button("Créer la séance")

    if not creer:
        return

    # La date saisie est lue dans le fuseau local, puis convertie en UTC pour la base.
    dt_locale = datetime.combine(date_seance, heure_seance, tzinfo=fuseau_local)

    if dt_locale <= datetime.now(fuseau_local):
        st.error("La séance doit être programmée dans le futur.")
        return

    if not salle_choisie.get("capacite"):
        st.error("La salle doit avoir une capacité définie.")
        return

    try:
        (
            client.table("seances")
            .insert(
                {
                    "film_id": film_choisi["id"],
                    "salle_id": salle_choisie["id"],
                    "date_heure": dt_locale.astimezone(timezone.utc).isoformat(),
                    "prix": prix,
                }
            )
            .execute()
        )
    except Exception as exc:
        st.error(
            "Création impossible. Vérifie que le film t’appartient, "
            "que la salle est active et que la date est future."
        )
        st.caption(f"Détail technique : {exc}")
        return

    st.session_state["flash"] = "Séance créée."
    st.rerun()


def _afficher_seances(client, films):
    """Liste les séances programmées pour les films du vendeur."""
    st.subheader("Séances de mes films")

    film_ids = [film["id"] for film in films]

    try:
        seances = (
                client.table("seances")
                .select(
                    "id,film_id,date_heure,prix,"
                    "film:films!seances_film_id_fkey(titre),"
                    "salle:salles!seances_salle_id_fkey(nom)"
                )
                .in_("film_id", film_ids)
                .order("date_heure")
                .limit(500)
                .execute()
                .data
                or []
        )
    except Exception as exc:
        st.error("Impossible de charger les séances.")
        st.caption(f"Détail technique : {exc}")
        return

    if not seances:
        st.info("Aucune séance programmée pour l’instant.")
        return

    st.dataframe(
        [
            {
                "Film": (row.get("film") or {}).get("titre", "—"),
                "Séance": row.get("date_heure"),
                "Salle": (row.get("salle") or {}).get("nom", "—"),
                "Prix (€)": row.get("prix"),
            }
            for row in seances
        ],
        hide_index=True,
    )


def render():
    client, user, _ = require_context("vendeur")

    st.title("🎞️ Espace vendeur")
    st.write("Gère tes films, programme des séances et consulte les séances à venir.")

    films = _charger_films(client, user.id)
    if films is None:
        return

    _formulaire_ajout_film(client, user.id)

    st.subheader("Mes films")

    if not films:
        st.info("Ajoute un film avant de programmer une séance.")
        return

    for film in films:
        _afficher_film(client, user.id, film)

    st.divider()
    _formulaire_seance(client, user.id, films)

    st.divider()
    _afficher_seances(client, films)

