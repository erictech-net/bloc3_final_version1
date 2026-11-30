import streamlit as st


def afficher_banniere_rgpd():
    if st.session_state.get("rgpd_choix") is not None:
        return

    st.info(
        "Votre consentement pour les éléments essentiels au fonctionnement du site. "
        "Tu peux choisir tes préférences pour les éléments facultatifs.",
        icon="🔒",
    )

    mesure_audience = st.checkbox(
        "Autoriser la mesure d’audience",
        key="rgpd_mesure_audience",
    )
    personnalisation = st.checkbox(
        "Autoriser la personnalisation",
        key="rgpd_personnalisation",
    )

    col1, col2, col3 = st.columns(3)

    if col1.button("Tout accepter", key="rgpd_accepter"):
        st.session_state["rgpd_choix"] = {
            "mesure_audience": True,
            "personnalisation": True,
        }
        st.rerun()

    if col2.button("Refuser les options", key="rgpd_refuser"):
        st.session_state["rgpd_choix"] = {
            "mesure_audience": False,
            "personnalisation": False,
        }
        st.rerun()

    if col3.button("Enregistrer mes choix", key="rgpd_enregistrer"):
        st.session_state["rgpd_choix"] = {
            "mesure_audience": mesure_audience,
            "personnalisation": personnalisation,
        }
        st.rerun()
