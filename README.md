CineCréa, la billetterie de cinéma sécurisée
CineCréa est une application de réservation de séances de cinéma. Elle gère la création de comptes, la réservation, la
délivrance des billets et la gestion des rôles (admin, vendeur, client). La sécurité est au cœur du projet, avec
authentification par JWT et accès aux données contrôlé par Supabase (RLS).

voici le shema pour comprendre:

                 ┌──────────────────────────┐
                 │   Utilisateur (navigateur)│
                 │  client / vendeur / admin │
                 └─────────────┬────────────┘
                               │ HTTPS
                               ▼
                 ┌──────────────────────────┐
                 │   app.py (Streamlit)      │
                 │   - Interface             │
                 │   - Clé ANON uniquement   │
                 │   - Secrets via           │
                 │     st.secrets / .env     │
                 └───────┬──────────┬───────┘
                         │          │
        Login, JWT ──────┘          └────── Requêtes (JWT utilisateur)
                         │                          │
                         ▼                          ▼
        ┌────────────────────────────────────────────────────────┐
        │                      Supabase                          │
        │  ┌──────────────┐   ┌─────────────────────────────┐    │
        │  │  Auth        │   │  PostgreSQL                 │    │
        │  │  (comptes,   │   │  - séances, réservations,   │    │
        │  │   JWT)       │   │    billets, rôles           │    │
        │  └──────────────┘   │  - Politiques RLS           │    │
        │                     └─────────────────────────────┘    │
        └───────────────────────────▲────────────────────────────┘
                                    │ SERVICE_ROLE_KEY
                                    │ (contourne la RLS)
                 ┌──────────────────┴───────────┐
                 │   app_cinecrea.py (FastAPI)  │
                 │   - Opérations admin         │
                 │   - Étape future             │
                 └──────────────────────────────┘

