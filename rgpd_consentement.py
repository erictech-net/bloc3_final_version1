# rgpd_consentement.py
# Je gère ici la bannière de consentement RGPD et le lecteur audio de page avec réglage de vitesse.

# rgpd_consentement.py
# Je gère ici la bannière de consentement RGPD conforme avec 3 options :
# 1. Tout accepter
# 2. Tout refuser (hors cookies de session indispensables)
# 3. Choix des préférences (personnalisation granulaire)

import streamlit as st

def afficher_banniere_rgpd():
    """
    J'affiche une bannière RGPD complète avec 3 boutons d'action.
    """
    # Initialisation de l'état du consentement dans la session Streamlit
    if "rgpd_status" not in st.session_state:
        st.session_state.rgpd_status = "non_defini"  # 'non_defini', 'accepte', 'refuse', 'personnalise'
    if "show_preferences" not in st.session_state:
        st.session_state.show_preferences = False
    if "cookies_analytiques" not in st.session_state:
        st.session_state.cookies_analytiques = True
    if "cookies_preferences" not in st.session_state:
        st.session_state.cookies_preferences = True

    # La bannière s'affiche tant que l'utilisateur n'a pas fait son choix
    if st.session_state.rgpd_status == "non_defini":
        st.markdown("""
        <div style="
            background: linear-gradient(90deg, #0D0628 0%, #050C24 100%);
            border: 2px solid #D4AF37;
            border-radius: 12px;
            padding: 18px 24px;
            margin-bottom: 25px;
            box-shadow: 0 6px 20px rgba(0,0,0,0.6);
            color: #FFFFFF;
        ">
            <div style="font-size: 16px; font-weight: bold; color: #F5E6A8; margin-bottom: 8px;">
                🍪 Gestion du consentement & Vie privée (RGPD)
            </div>
            <div style="font-size: 13px; line-height: 1.5; margin-bottom: 12px;">
                Je respecte votre vie privée. Cette application utilise des jetons de session JWT (Supabase Auth) 
                strictement nécessaires à votre authentification sécurisée et à la réservation de séances, ainsi que des 
                cookies optionnels pour mesurer l'audience et sauvegarder vos préférences.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Alignement des 3 boutons
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("✅ Tout accepter", key="btn_rgpd_accept_all", use_container_width=True):
                st.session_state.rgpd_status = "accepte"
                st.session_state.cookies_analytiques = True
                st.session_state.cookies_preferences = True
                st.rerun()

        with col2:
            if st.button("❌ Tout refuser", key="btn_rgpd_refuse_all", use_container_width=True):
                st.session_state.rgpd_status = "refuse"
                st.session_state.cookies_analytiques = False
                st.session_state.cookies_preferences = False
                st.rerun()

        with col3:
            if st.button("⚙️ Choix préférences", key="btn_rgpd_preferences", use_container_width=True):
                st.session_state.show_preferences = not st.session_state.show_preferences

        # Panneau de sélection granulaire des préférences
        if st.session_state.show_preferences:
            with st.expander("🛠️ Personnaliser mes choix de confidentialité", expanded=True):
                st.markdown("---")
                st.write("**1. Cookies Essentiels (Obligatoires)**")
                st.caption("Indispensables au maintien de la session JWT et aux réservations de billets.")
                st.checkbox("Authentification & Sécurité (JWT)", value=True, disabled=True, key="chk_essential")

                st.write("**2. Cookies Analytiques (Optionnels)**")
                st.caption("Permettent d'évaluer la fréquentation et la consultation du catalogue.")
                analytiques = st.checkbox("Mesure d'audience anonyme", value=st.session_state.cookies_analytiques, key="chk_analytics")

                st.write("**3. Cookies de Confort (Optionnels)**")
                st.caption("Permettent de mémoriser vos réglages de vitesse de lecture vocale.")
                preferences = st.checkbox("Mémorisation de la vitesse audio", value=st.session_state.cookies_preferences, key="chk_prefs")

                if st.button("💾 Enregistrer mes choix", key="btn_save_custom_prefs"):
                    st.session_state.rgpd_status = "personnalise"
                    st.session_state.cookies_analytiques = analytiques
                    st.session_state.cookies_preferences = preferences
                    st.success("Vos préférences ont été enregistrées.")
                    st.rerun()
                if st.button("🍪 Gérer mes préférences RGPD", key="btn_reopen_rgpd"):
                    st.session_state.rgpd_status = "non_defini"
                    st.rerun()
