# storage_utils.py
# Gestion de la compression et de l'envoi d'affiches (images ) vers Supabase Storage.

import io
import streamlit as st
from PIL import Image

def uploader_et_associer_affiche(supabase, uploaded_file, film_id: str) -> str:
    """
    Redimensionne l'image en 300x450 (format affiche WebP), l'envoie sur Supabase Storage 
    et met à jour la colonne 'poster_url' de la table 'films'.
    """
    try:
        # 1. Ouverture de l'image et conversion RGB
        image = Image.open(uploaded_file)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")
            
        # 2. Redimensionnement optimisé (Format 2:3 pour affiche)
        image.thumbnail((300, 450))

        # 3. Compression en mémoire sans fichier temporaire sur le disque
        buffer = io.BytesIO()
        image.save(buffer, format="WEBP", quality=82)
        buffer_data = buffer.getvalue()

        file_name = f"poster_{film_id}.webp"

        # 4. Envoi vers le bucket Supabase Storage 'posters'
        supabase.storage.from_("posters").upload(
            file_name,
            buffer_data,
            file_options={"content-type": "image/webp", "upsert": "true"}
        )

        # 5. Récupération de l'URL publique
        public_url = supabase.storage.from_("posters").get_public_url(file_name)

        # 6. Mise à jour de la ligne du film dans la base SQL
        supabase.table("films").update({"poster_url": public_url}).eq("id", film_id).execute()

        # Vider le cache du catalogue pour afficher la nouvelle image immédiatement
        st.cache_data.clear()

        return public_url

    except Exception as e:
        raise RuntimeError(f"Erreur lors du traitement de l'affiche : {str(e)}")
