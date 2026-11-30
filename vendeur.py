from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo

import streamlit as st

from supabase_client import require_context


def render():
    client, user, _ = require_context("vendeur")

    st.title("🎞️ Espace vendeur")
    st.write("Gère tes films, programme des séances et consulte les séances à venir.")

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

        if submitted:
            if not titre.strip():
                st.error("Le titre est obligatoire.")
            elif poster_url.strip() and not poster_url.strip().startswith("https://"):
                st.error("L’URL de l’affiche doit commencer par https://.")
            else:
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
                                "vendeur_id": user.id,
                            }
                        )
                        .execute()
                    )
                    st.success("Film ajouté.")
                    st.rerun()
                except Exception as exc:
                    st.error("Impossible d’ajouter le film.")
                    st.caption(str(exc))

    films = (
        client.table("films")
        .select("id,titre,genre,poster_url,description,note,published")
        .eq("vendeur_id", user.id)
        .order("titre")
        .execute()
        .data
        or []
    )

    st.subheader("Mes films")

    if not films:
        st.info("Ajoute un film avant de programmer une séance.")
        return

    for film in films:
        with st.container(border=True):
            st.subheader(film["titre"])
            st.caption(
                f"{film.get('genre') or 'Genre non précisé'} · "
                f"Note : {film.get('note', 0)}/10 · "
                f"{'Publié' if film.get('published') else 'Brouillon'}"
            )
            st.text(film.get("description") or "")

            with st.expander("Modifier le film"):
                with st.form(f"edit_film_{film['id']}"):
                    titre_edit = st.text_input(
                        "Titre",
                        value=film["titre"],
                        key=f"title_{film['id']}",
                    )
                    genre_edit = st.text_input(
                        "Genre",
                        value=film.get("genre") or "",
                        key=f"genre_{film['id']}",
                    )
                    poster_edit = st.text_input(
                        "URL de l’affiche",
                        value=film.get("poster_url") or "",
                        key=f"poster_{film['id']}",
                    )
                    description_edit = st.text_area(
                        "Description",
                        value=film.get("description") or "",
                        key=f"description_{film['id']}",
                    )
                    published_edit = st.checkbox(
                        "Publié",
                        value=bool(film.get("published")),
                        key=f"published_{film['id']}",
                    )
                    save = st.form_submit_button("Enregistrer")

                if save:
                    if not titre_edit.strip():
                        st.error("Le titre est obligatoire.")
                    elif poster_edit.strip() and not poster_edit.strip().startswith(
                        "https://"
                    ):
                        st.error("L’URL de l’affiche doit commencer par https://.")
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
                                .eq("id", film["id"])
                                .eq("vendeur_id", user.id)
                                .execute()
                            )
                            st.success("Film mis à jour.")
                            st.rerun()
                        except Exception as exc:
                            st.error("Impossible de modifier le film.")
                            st.caption(str(exc))

            if film.get("published"):
                if st.button(
                    "Dépublier le film",
                    key=f"unpublish_{film['id']}",
                ):
                    try:
                        (
                            client.table("films")
                            .update({"published": False})
                            .eq("id", film["id"])
                            .eq("vendeur_id", user.id)
                            .execute()
                        )
                        st.success("Film dépublié. Ses données sont conservées.")
                        st.rerun()
                    except Exception as exc:
                        st.error("Impossible de dépublier le film.")
                        st.caption(str(exc))

    st.divider()
    st.subheader("Programmer une séance")

    try:
        rooms = (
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
        st.caption(str(exc))
        rooms = []

    if not rooms:
        st.info("Aucune salle active n’est disponible.")
    else:
        timezone_name = st.secrets.get("APP_TIMEZONE", "Europe/Paris")
        local_timezone = ZoneInfo(timezone_name)

        with st.form("add_screening"):
            selected_film = st.selectbox(
                "Film",
                films,
                format_func=lambda item: item["titre"],
            )
            selected_room = st.selectbox(
                "Salle",
                rooms,
                format_func=lambda item: (
                    f"{item['nom']} — capacité {item.get('capacite') or 'non définie'}"
                ),
            )
            screening_date = st.date_input("Date")
            screening_time = st.time_input(
                "Heure",
                value=time(hour=19, minute=0),
            )
            price = st.number_input(
                "Prix (€)",
                min_value=5.0,
                max_value=17.0,
                value=10.0,
                step=0.5,
            )
            create_screening = st.form_submit_button("Créer la séance")

        if create_screening:
            local_dt = datetime.combine(
                screening_date,
                screening_time,
            ).replace(tzinfo=local_timezone)

            if local_dt <= datetime.now(local_timezone):
                st.error("La séance doit être programmée dans le futur.")
            elif not selected_room.get("capacite"):
                st.error("La salle doit avoir une capacité définie.")
            else:
                try:
                    (
                        client.table("seances")
                        .insert(
                            {
                                "film_id": selected_film["id"],
                                "salle_id": selected_room["id"],
                                "date_heure": local_dt.astimezone(
                                    timezone.utc
                                ).isoformat(),
                                "prix": price,
                            }
                        )
                        .execute()
                    )
                    st.success("Séance créée.")
                    st.rerun()
                except Exception as exc:
                    st.error(
                        "Création impossible. Vérifie que le film t’appartient, "
                        "que la salle est active et que la date est future."
                    )
                    st.caption(str(exc))

    st.divider()
    st.subheader("Séances de mes films")

    film_ids = [film["id"] for film in films]

    if film_ids:
        try:
            screenings = (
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

            st.dataframe(
                [
                    {
                        "Film": (row.get("film") or {}).get("titre", "—"),
                        "Séance": row.get("date_heure"),
                        "Salle": (row.get("salle") or {}).get("nom", "—"),
                        "Prix": row.get("prix"),
                    }
                    for row in screenings
                ],
                use_container_width=True,
                hide_index=True,
            )
        except Exception as exc:
            st.error("Impossible de charger les séances.")
            st.caption(str(exc))
