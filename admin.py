import streamlit as st
from supabase_client import require_context


def _changer_profil(client, profile_id, changes, message):
    """Met à jour un profil. st.rerun() est hors du try pour ne pas être intercepté."""
    try:
        (
            client.table("profiles")
            .update(changes)
            .eq("id", profile_id)
            .execute()
        )
    except Exception as exc:
        st.error("Mise à jour impossible.")
        st.caption(f"Détail technique : {exc}")
        return

    st.session_state["flash"] = message
    st.rerun()


def _afficher_comptes(client, user):
    """Onglet Comptes : liste, filtre et actions d'activation ou de désactivation."""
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
        st.caption(f"Détail technique : {exc}")
        return

    st.subheader(f"Comptes ({len(profiles)})")

    status_filter = st.selectbox(
        "Filtrer",
        ["Tous", "À confirmer", "Inactifs", "Actifs"],
        key="admin_accounts_filter",
    )

    filtered = profiles

    if status_filter == "À confirmer":
        filtered = [
            profile
            for profile in profiles
            if not profile.get("email_confirmed_at")
            or profile.get("validation_status") == "pending"
        ]
    elif status_filter == "Inactifs":
        filtered = [profile for profile in profiles if not profile.get("is_active")]
    elif status_filter == "Actifs":
        filtered = [profile for profile in profiles if profile.get("is_active")]

    st.dataframe(
        [
            {
                "Nom": profile.get("full_name") or "—",
                "Email": profile.get("email") or "—",
                "Rôle": profile.get("role"),
                "Validation": profile.get("validation_status"),
                "Email confirmé": bool(profile.get("email_confirmed_at")),
                "Actif": bool(profile.get("is_active")),
                "Créé le": profile.get("created_at"),
            }
            for profile in filtered
        ],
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
            st.write(f"**{name}** : {profile.get('role')}")

        with col_state:
            st.write("Actif" if is_active else "Inactif")

        with col_action:
            # Un administrateur ne peut pas désactiver son propre compte.
            if is_self:
                st.caption("Compte actuel")
            elif is_active:
                if st.button("Désactiver", key=f"deactivate_{profile_id}"):
                    _changer_profil(
                        client,
                        profile_id,
                        {"is_active": False},
                        "Compte désactivé.",
                    )
            else:
                # Un client doit avoir confirmé son email avant activation.
                can_activate = not is_client or email_confirmed

                if st.button(
                    "Activer / approuver",
                    key=f"activate_{profile_id}",
                    disabled=not can_activate,
                ):
                    changes = {"is_active": True}
                    if is_client:
                        changes["validation_status"] = "approved"

                    _changer_profil(
                        client,
                        profile_id,
                        changes,
                        "Compte activé.",
                    )

                if is_client and not email_confirmed:
                    st.caption("Email à confirmer avant activation.")


def _afficher_reservations(client):
    """Onglet Réservations : 200 dernières réservations, en lecture seule."""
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
    except Exception as exc:
        st.error("Impossible de charger les réservations.")
        st.caption(f"Détail technique : {exc}")
        return

    if not reservations:
        st.info("Aucune réservation enregistrée.")
        return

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
        hide_index=True,
    )


def _afficher_journal(client):
    """Onglet Journal : 100 derniers événements, en lecture seule."""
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
    except Exception as exc:
        st.error("Impossible de charger le journal.")
        st.caption(f"Détail technique : {exc}")
        return

    if not logs:
        st.info("Aucun événement enregistré.")
        return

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
        hide_index=True,
    )


def render():
    client, user, _ = require_context("admin")

    flash = st.session_state.pop("flash", None)
    if flash:
        st.success(flash)

    st.title("🛡️ Administration")
    st.caption("Comptes, réservations et journal des événements.")

    comptes_tab, reservations_tab, journal_tab = st.tabs(
        ["Comptes", "Réservations", "Journal"]
    )

    with comptes_tab:
        _afficher_comptes(client, user)

    with reservations_tab:
        _afficher_reservations(client)

    with journal_tab:
        _afficher_journal(client)


if __name__ == "__main__":
    render()
