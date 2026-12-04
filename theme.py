import streamlit as st


def apply_theme():
    st.markdown(
        """
        <style>
        :root {
            --cinema-green: #0B6B4A;
            --cinema-green-dark: #073B2E;
            --cinema-violet: #32104F;
            --cinema-violet-dark: #1B0A2A;
            --cinema-gold: #D4AF37;
            --cinema-gold-hover: #F0C95A;
            --cinema-white: #FFFFFF;
            --cinema-light: #F7F3E8;
        }

        /* Fond principal en dégradé vert / violet foncé */
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(
                    circle at top right,
                    rgba(50, 16, 79, 0.92),
                    transparent 42%
                ),
                linear-gradient(
                    135deg,
                    var(--cinema-green-dark),
                    var(--cinema-violet-dark)
                );
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                var(--cinema-green),
                var(--cinema-violet)
            );
        }

        /* Texte blanc sur les fonds verts et violets */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] * {
            color: var(--cinema-white);
        }

        h1, h2, h3, h4, h5, h6,
        .stMarkdown p,
        .stMarkdown li,
        [data-testid="stWidgetLabel"] *,
        [data-testid="stCaptionContainer"] {
            color: var(--cinema-white) !important;
        }

        /* Cartes et formulaires sur fond vert foncé translucide */
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stForm"] {
            background: rgba(7, 59, 46, 0.72);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-radius: 14px;
        }

        /* Boutons dorés avec texte vert foncé */
        .stButton > button,
        .stFormSubmitButton > button,
        [data-testid="baseButton-primary"] {
            background: var(--cinema-gold) !important;
            color: var(--cinema-green-dark) !important;
            border: 1px solid var(--cinema-gold) !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            transition: all 0.15s ease-in-out;
        }

        .stButton > button *,
        .stFormSubmitButton > button *,
        [data-testid="baseButton-primary"] * {
            color: var(--cinema-green-dark) !important;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        [data-testid="baseButton-primary"]:hover {
            background: var(--cinema-gold-hover) !important;
            border-color: var(--cinema-gold-hover) !important;
            transform: translateY(-1px);
        }

        /* Champs clairs : texte vert foncé */
        input,
        textarea,
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div {
            background: var(--cinema-white) !important;
            color: var(--cinema-green-dark) !important;
            border-radius: 8px !important;
        }

        input::placeholder,
        textarea::placeholder {
            color: #527064 !important;
        }

        /* Alertes sur fond clair : texte vert foncé */
        [data-testid="stAlert"] {
            background: var(--cinema-light) !important;
            border-radius: 10px;
        }

        [data-testid="stAlert"] *,
        [data-testid="stAlert"] p {
            color: var(--cinema-white-green-dark) !important;
        }

        /* Liens et valeurs mises en évidence */
        a {
            color: var(--cinema-white-gold-hover) !important;
        }

        [data-testid="stMetricValue"] {
            color: var(--cinema-white) !important;
        }

        /* Tableau admin : variables de couleurs du composant Streamlit */
        [data-testid="stDataFrame"] {
            --gdg-bg-cell: #FFFFFF;
            --gdg-color: #073B2E;
            --gdg-bg-header: #D4AF37;
            --gdg-color-header: #073B2E;
            border-radius: 10px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
