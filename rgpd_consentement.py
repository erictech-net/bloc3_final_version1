# rgpd_consentement.py
# Je gère ici la bannière de consentement RGPD et le lecteur audio de page avec réglage de vitesse.

import streamlit as st

def afficher_banniere_rgpd():
    """Affiche la bannière RGPD fixe tant que l'utilisateur n'a pas accepté."""
    if "rgpd_accepte" not in st.session_state:
        st.session_state.rgpd_accepte = False

    if not st.session_state.rgpd_accepte:
        st.info("🍪 **Consentement RGPD** : Ce site utilise des jetons de session JWT strictement nécessaires à votre authentification sécurisée et à vos réservations.")
        if st.button("Accepter & Continuer", key="btn_rgpd_confirm"):
            st.session_state.rgpd_accepte = True
            st.rerun()

def afficher_lecteur_audio(titre_page: str, contenu_texte: str):
    """
    Je propose un lecteur audio de page avec sélecteur de vitesse de la voix (0.5x à 2.0x).
    Pourquoi : Rendre l'application accessible aux personnes malvoyantes.
    """
    with st.expander("🔊 Écouter le résumé de cette page (Lecteur Audio & Vitesse)"):
        vitesse = st.select_slider(
            "Vitesse de la voix :",
            options=[0.5, 0.75, 1.0, 1.25, 1.5, 2.0],
            value=1.0,
            format_func=lambda x: f"{x}x",
            key=f"vitesse_audio_{titre_page}"
        )
        texte_clean = contenu_texte.replace('"', "'").replace('\n', ' ')
        
        st.components.v1.html(f"""
            <div style="font-family: sans-serif; color: #FFFFFF;">
                <button onclick="lire()" style="background: #F5E6A8; color: #050C24; border: none; padding: 8px 16px; border-radius: 6px; font-weight: bold; cursor: pointer;">
                    ▶️ Lecture ({vitesse}x)
                </button>
                <button onclick="stop()" style="background: #4C268F; color: #FFFFFF; border: none; padding: 8px 16px; border-radius: 6px; margin-left: 8px; cursor: pointer;">
                    ⏹️ Arrêter
                </button>
            </div>
            <script>
                function lire() {{
                    window.speechSynthesis.cancel();
                    var msg = new SpeechSynthesisUtterance("{titre_page}. {texte_clean}");
                    msg.lang = 'fr-FR';
                    msg.rate = {vitesse};
                    window.speechSynthesis.speak(msg);
                }}
                function stop() {{ window.speechSynthesis.cancel(); }}
            </script>
        """, height=55)
