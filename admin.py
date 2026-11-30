import streamlit as st

from supabase_client import require_context


def render():
    client, user, _ = require_context("admin")

    st.title("🛡️ Administration")
    st.caption("Comptes, réservations et journal des événements.")

    try:
        profiles = (
            client.table("profiles")
            .select(
                "id,email,full_name,role,is_active,validation_status,"
                "email_confirmed_at,created_at"
            )
            .order("created_at", desc=True)
            .limit(1000)
            .execute()
            .data
            or []
        )
    except Exception as exc:
        st.error("Impossible de charger les comptes.")
        st.caption(str(exc))
        return

    accounts_tab, bookings_tab, logs_tab = st.tabs(
        ["Comptes", "Réservations", "Journal"]
    )

    with accounts_tab:
        st.subheader(f"Comptes ({len(profiles)})")

        status_filter = st.selectbox(
            "Filtrer",
            ["Tous", "À confirmer", "Inactifs", "Actifs"],
            key="admin_accounts_filter",
        )

        filtered = profiles
        if status_filter == "À confirmer":
            filtered = [
                p for p in profiles
                if not p.get("email_confirmed_at")
                or p.get("validation_status") == "pending"
            ]
        elif status_filter == "Inactifs":
            filtered = [p for p in profiles if not p.get("is_active")]
        elif status_filter == "Actifs":
            filtered = [p for p in profiles if p.get("is_active")]

        st.dataframe(
            [
                {
                    "Nom": p.get("full_name") or "—",
                    "Email": p.get("email") or "—",
                    "Rôle": p.get("role"),
                    "Validation": p.get("validation_status"),
                    "Email confirmé": bool(p.get("email_confirmed_at")),
                    "Actif": bool(p.get("is_active")),
                    "Créé le": p.get("created_at"),
                }
                for p in filtered
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("#### Actions")

        for profile in filtered:
            profile_id = profile["id"]
            name = profile.get("full_name") or profile.get("email") or profile_id
            is_self = str(profile_id) == str(user.id)
            is_active = bool(profile.get("is_active"))
            is_client = profile.get("role") == "client"
            email_confirmed = bool(profile.get("email_confirmed_at"))

            col_name, col_state, col_action = st.columns([3, 1, 1])

            with col_name:
                st.write(f"**{name}** — {profile.get('role')}")

            with col_state:
                st.write("Actif" if is_active else "Inactif")

            with col_action:
                if is_self:
                    st.caption("Compte actuel")
                    continue

                if is_active:
                    if st.button(
                        "Désactiver",
                        key=f"deactivate_{profile_id}",
                    ):
                        try:
                            (
                                client.table("profiles")
                                .update({"is_active": False})
                                .eq("id", profile_id)
                                .execute()
                            )
                            st.success("Compte désactivé.")
                            st.rerun()
                        except Exception as exc:
                            st.error("Désactivation impossible.")
                            st.caption(str(exc))
                else:
                    can_activate = not is_client or email_confirmed

                    if st.button(
                        "Activer / approuver",
                        key=f"activate_{profile_id}",
                        disabled=not can_activate,
                    ):
                        try:
                            changes = {"is_active": True}
                            if is_client:
                                changes["validation_status"] = "approved"

                            (
                                client.table("profiles")
                                .update(changes)
                                .eq("id", profile_id)
                                .execute()
                            )
                            st.success("Compte activé.")
                            st.rerun()
                        except Exception as exc:
                            st.error("Activation impossible.")
                            st.caption(str(exc))

                    if is_client and not email_confirmed:
                        st.caption("Email à confirmer avant activation.")

    with bookings_tab:
        st.subheader("Réservations récentes")

        try:
            reservations = (
                client.table("reservations")
                .select(
                    "id,client_name,client_id,seance_id,total_price,"
                    "status,payment_status,created_at"
                )
                .order("created_at", desc=True)
                .limit(200)
                .execute()
                .data
                or []
            )

            if reservations:
                st.dataframe(
                    [
                        {
                            "Réservation": row.get("id"),
                            "Client": row.get("client_name") or "—",
                            "ID client": row.get("client_id"),
                            "Séance": row.get("seance_id"),
                            "Prix": row.get("total_price"),
                            "Statut": row.get("status"),
                            "Paiement": row.get("payment_status"),
                            "Créée le": row.get("created_at"),
                        }
                        for row in reservations
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Aucune réservation enregistrée.")
        except Exception as exc:
            st.error("Impossible de charger les réservations.")
            st.caption(str(exc))

    with logs_tab:
        st.subheader("Journal des événements")

        try:
            logs = (
                client.table("audit_logs")
                .select("created_at,actor_id,entity,action,row_id")
                .order("created_at", desc=True)
                .limit(100)
                .execute()
                .data
                or []
            )

            if logs:
                st.dataframe(
                    [
                        {
                            "Date": row.get("created_at"),
                            "Acteur": row.get("actor_id") or "Système",
                            "Objet": row.get("entity"),
                            "Action": row.get("action"),
                            "ID": row.get("row_id"),
                        }
                        for row in logs
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Aucun événement enregistré.")
        except Exception as exc:
            st.error("Impossible de charger le journal.")
            st.caption(str(exc))
