
# rgpd_consentement.py
# Je gère ici la bannière de consentement RGPD conforme avec 3 options :
# 1. Tout accepter
# 2. Tout refuser (hors cookies de session indispensables)
# 3. Choix des préférences (personnalisation granulaire)
# rgpd_consentement.py
# Module regroupant la bannière RGPD (3 choix) et le lecteur vocal 100% local/hors-ligne.

import streamlit as st

def afficher_lecteur_audio_local(titre_page: str, contenu_texte: str):
    """
    Lecteur vocal 100% local (sans aucune connexion internet ni API externe).
    Utilise l'API Web Speech native du navigateur (window.speechSynthesis).
    """
    # Vérification si l'utilisateur a autorisé le lecteur vocal dans ses préférences RGPD
    if not st.session_state.get("cookies_audio_local", True):
        return

    with st.expander("🔊 Écouter cette page (Lecteur local hors-ligne)"):
        # Sélecteur de vitesse de la voix
        vitesse = st.select_slider(
            "Vitesse de la voix :",
            options=[0.5, 0.75, 1.0, 1.25, 1.5, 2.0],
            value=st.session_state.get("vitesse_audio_pref", 1.0),
            format_func=lambda x: f"{x}x",
            key=f"vitesse_audio_{titre_page}"
        )
        st.session_state.vitesse_audio_pref = vitesse
        
        # Nettoyage du texte pour la transmission JavaScript
        texte_clean = contenu_texte.replace('"', "'").replace('\n', ' ').replace('\\', ' ')
        
        # Injection du script JavaScript exécution 100% locale sur le navigateur client
        st.components.v1.html(f"""
            <div style="font-family: system-ui, sans-serif; color: #FFFFFF; padding: 4px 0;">
                <button onclick="lireLocal()" style="
                    background: linear-gradient(135deg, #F5E6A8 0%, #D4AF37 100%);
                    color: #050C24; border: none; padding: 8px 16px; border-radius: 6px;
                    font-weight: bold; cursor: pointer; box-shadow: 0 2px 6px rgba(0,0,0,0.3);">
                    ▶️ Lecture locale ({vitesse}x)
                </button>
                <button onclick="pauseLocal()" style="
                    background: #3B1C70; color: #FFFFFF; border: none; padding: 8px 16px;
                    border-radius: 6px; margin-left: 8px; font-weight: bold; cursor: pointer;">
                    ⏸️ Pause / Reprendre
                </button>
                <button onclick="stopLocal()" style="
                    background: #4C268F; color: #FFFFFF; border: none; padding: 8px 16px;
                    border-radius: 6px; margin-left: 8px; font-weight: bold; cursor: pointer;">
                    ⏹️ Arrêter
                </button>
            </div>

            <script>
                // Moteur de synthèse vocale locale du système / navigateur (hors-ligne)
                function lireLocal() {{
                    if ('speechSynthesis' in window) {{
                        window.speechSynthesis.cancel(); // Réinitialisation
                        var msg = new SpeechSynthesisUtterance("{titre_page}. {texte_clean}");
                        msg.lang = 'fr-FR';
                        msg.rate = {vitesse};
                        window.speechSynthesis.speak(msg);
                    }} else {{
                        alert("Votre navigateur ne supporte pas la synthèse vocale locale.");
                    }}
                }}

                function pauseLocal() {{
                    if (window.speechSynthesis.speaking) {{
                        if (window.speechSynthesis.paused) {{
                            window.speechSynthesis.resume();
                        }} else {{
                            window.speechSynthesis.pause();
                        }}
                    }}
                }}

                function stopLocal() {{
                    if ('speechSynthesis' in window) {{
                        window.speechSynthesis.cancel();
                    }}
                }}
            </script>
        """, height=65)


def afficher_banniere_rgpd():
    """
    Bannière de consentement RGPD avec 3 choix :
    1. ✅ Tout accepter
    2. ❌ Tout refuser (hors session JWT indispensable)
    3. ⚙️ Choix préférences (gestion de l'audio local et des statistiques)
    """
    if "rgpd_status" not in st.session_state:
        st.session_state.rgpd_status = "non_defini"
    if "show_preferences" not in st.session_state:
        st.session_state.show_preferences = False
    if "cookies_analytiques" not in st.session_state:
        st.session_state.cookies_analytiques = False
    if "cookies_audio_local" not in st.session_state:
        st.session_state.cookies_audio_local = True

    # Affichage de la bannière si le statut n'est pas défini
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
                Cette application utilise des jetons de session JWT (Supabase Auth) strictement nécessaires 
                à votre authentification sécurisée et à la réservation de séances, ainsi qu'un synthétiseur vocale 
                <strong>100% local (sans aucune connexion externe)</strong> pour l'accessibilité.
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("✅ Tout accepter", key="btn_rgpd_accept_all", use_container_width=True):
                st.session_state.rgpd_status = "accepte"
                st.session_state.cookies_analytiques = True
                st.session_state.cookies_audio_local = True
                st.rerun()

        with col2:
            if st.button("❌ Tout refuser", key="btn_rgpd_refuse_all", use_container_width=True):
                st.session_state.rgpd_status = "refuse"
                st.session_state.cookies_analytiques = False
                st.session_state.cookies_audio_local = False
                st.rerun()

        with col3:
            if st.button("⚙️ Choix préférences", key="btn_rgpd_preferences", use_container_width=True):
                st.session_state.show_preferences = not st.session_state.show_preferences

        # Panneau granulaire des préférences
        if st.session_state.show_preferences:
            with st.expander("🛠️ Personnaliser mes choix de confidentialité & d'accessibilité", expanded=True):
                st.markdown("---")
                st.write("**1. Session & Sécurité (Obligatoires)**")
                st.caption("Jetons de session JWT Supabase indispensables pour l'authentification et les réservations.")
                st.checkbox("Jetons de session JWT", value=True, disabled=True, key="chk_jwt_sec")

                st.write("**2. Lecteur Vocal Local (Optionnel)**")
                st.caption("Autorise l'activation de la synthèse vocale hors-ligne (moteur JS natif du navigateur, 0 requêtes réseau).")
                audio_local = st.checkbox("Activer la synthèse vocale locale", value=st.session_state.cookies_audio_local, key="chk_audio_loc")

                st.write("**3. Statistiques anonymes (Optionnel)**")
                st.caption("Permet d'évaluer la consultation du catalogue de façon anonyme.")
                analytiques = st.checkbox("Statistiques de consultation", value=st.session_state.cookies_analytiques, key="chk_stats")

                if st.button("💾 Enregistrer mes préférences", key="btn_save_rgpd_prefs"):
                    st.session_state.rgpd_status = "personnalise"
                    st.session_state.cookies_audio_local = audio_local
                    st.session_state.cookies_analytiques = analytiques
                    st.success("Vos préférences ont été enregistrées.")
                    st.rerun()

Utilisation dans app.py
Dans votre fichier principal app.py, vous pouvez appeler directement ces deux fonctions du même module :

from rgpd_consentement import afficher_banniere_rgpd, afficher_lecteur_audio_local

# 1. En-tête et bannière RGPD
afficher_banniere_rgpd()

# 2. Lecteur vocal local de page (ne s'affichera que si l'utilisateur ne l'a pas désactivé dans la RGPD)
afficher_lecteur_audio_local(
    "Cinéma Premier",
    "Bienvenue sur la plateforme du Cinéma Premier. Parcourez notre catalogue et réservez vos places en ligne."
)



                  
