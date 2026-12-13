# theme.py
# Je centralise ici l'injection CSS de notre charte graphique Violet sombre & Bleu très foncé avec accents Dorés.

import streamlit as st

def appliquer_charte_graphique():
    """
    Injecte le style CSS sur mesure.
    - Fonds sombres (#0D0628 et #050C24) avec textes Blanc (#FFFFFF) et Jaune Doré (#F5E6A8).
    - Fonds clairs / boutons dorés (#F5E6A8) avec textes Bleu très foncé (#050C24) pour une lisibilité maximale.
    """
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0D0628 0%, #050C24 65%, #081236 100%) !important;
        color: #FFFFFF !important;
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #050C24 0%, #0D0628 100%) !important;
        border-right: 2px solid #3B1C70 !important;
    }
    section[data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    h1, h2, h3, h4 {
        color: #F5E6A8 !important;
        font-weight: 700 !important;
    }
    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #F5E6A8 0%, #D4AF37 100%) !important;
        color: #0A1F44 !important;
        font-weight: 800 !important;
        border: 1px solid #FFE58F !important;
        border-radius: 8px !important;
        padding: 9px 20px !important;
        box-shadow: 0 4px 12px rgba(212, 175, 55, 0.3) !important;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #FFFFFF 0%, #F5E6A8 100%) !important;
        color: #020617 !important;
        transform: translateY(-2px);
    }
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background-color: #FFFDF7 !important;
        color: #0A1F44 !important;
        font-weight: 700 !important;
        border: 1px solid #D4AF37 !important;
    }
    .header-banner {
        background: linear-gradient(90deg, #18093C 0%, #0A1F44 50%, #18093C 100%);
        border-bottom: 2px solid #D4AF37;
        padding: 18px 25px;
        border-radius: 0 0 14px 14px;
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    </style>
    """, unsafe_allow_html=True)

def afficher_header():
    """Affiche un haut de page élégant et professionnel."""
    st.markdown("""
    <div class="header-banner">
        <div>
            <div style="color: #F5E6A8; font-size: 26px; font-weight: 800;">🎬 CINECREA </div>
            <div style="color: #FFFFFF; font-size: 13px;">Réservations en ligne & Sécurité SSL/RLS par Eric NGS</div>
        </div>
        <div style="color: #F5E6A8; font-size: 12px; font-weight: bold;">
            🔒 Supabase Auth & JWT
        </div>
    </div>
    """, unsafe_allow_html=True)

def afficher_footer():
    """
    J'affiche le bas de page officiel précisant la nature académique du projet et la version Beta.
    """
    st.markdown("""
    <div style="
        margin-top: 50px;
        padding: 25px 20px;
        background: linear-gradient(180deg, #050C24 0%, #0D0628 100%);
        border-top: 2px solid #D4AF37;
        border-radius: 12px 12px 0 0;
        text-align: center;
        color: #FFFFFF;
        font-size: 13px;
    ">
        <div style="color: #F5E6A8; font-weight: 800; font-size: 15px; margin-bottom: 6px;">
            🎓 PROJET ACADÉMIQUE — VERSION BETA v0.9 (ACCÈS RESTREINT)
        </div>
        <p style="margin: 4px 0; opacity: 0.9;">
            Cette application est un <strong>prototype de démonstration technique</strong> réservé exclusivement à la verification par des professionnels spécifiquement autorisés. Elle n'est pas destinée au grand public.
        </p>
        <p style="margin: 4px 0; color: #FFE58F; font-weight: bold;">
            ⚠️ AVERTISSEMENT PAIEMENT : Le module de paiement est <u>strictement fictif</u> (simulation de réservation temporaire). Aucun débit financier réel n'est effectué.
        </p>
        <div style="margin-top: 10px; opacity: 0.7; font-size: 11px;">
            Architecture : sécurisée  par: E.NGS
        </div>
    </div>
    """, unsafe_allow_html=True)
