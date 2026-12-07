from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch
import requests

LANGUAGE_CODES = {
    "es": "spa_Latn",
    "qu": "quy_Latn",
    "ay": "ayr_Latn",
}

LANGUAGE_NAMES = {
    "es": "Español",
    "qu": "Quechua (Quechua Sureño / Runasimi)",
    "ay": "Aimara (Aymara)",
}

MODEL_NAME = "facebook/nllb-200-distilled-600M"


class TranslationService:
    """
    Singleton service that provides translation using:
    - Primary: Google Gemini API (if GEMINI_API_KEY is configured) — best quality
    - Fallback: Meta NLLB-200 local model (always available, lower quality)
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def initialize(self):
        """Load the NLLB model into memory. Called once at server startup."""
        if self._initialized:
            return

        print(f"[*] Cargando modelo NLLB-200 en memoria RAM ({MODEL_NAME})...")
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        self._initialized = True
        print("[+] Modelo NLLB-200 cargado y listo.")

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Translate text. Tries Gemini first; falls back to NLLB-200.

        Args:
            text: Input text to translate (max 1000 chars).
            source_lang: 'es', 'qu', or 'ay'.
            target_lang: 'es', 'qu', or 'ay'.

        Returns:
            Translated string.

        Raises:
            ValueError: Unsupported language codes or same source/target.
            RuntimeError: Model not initialized.
        """
        if source_lang not in LANGUAGE_CODES:
            raise ValueError(f"Idioma de origen no soportado: '{source_lang}'. Use: {list(LANGUAGE_CODES.keys())}")
        if target_lang not in LANGUAGE_CODES:
            raise ValueError(f"Idioma de destino no soportado: '{target_lang}'. Use: {list(LANGUAGE_CODES.keys())}")
        if source_lang == target_lang:
            raise ValueError("El idioma de origen y destino no pueden ser el mismo.")

        from core.config import settings

        # --- Try Gemini first (best quality) ---
        if settings.GEMINI_API_KEY:
            result = self._translate_with_gemini(text, source_lang, target_lang, settings.GEMINI_API_KEY)
            if result:
                return result
            print("[!] Gemini falló, usando NLLB-200 como respaldo...")

        # --- Fallback: NLLB-200 ---
        return self._translate_with_nllb(text, source_lang, target_lang)

    # ------------------------------------------------------------------
    # Legacy method kept for router compatibility
    # ------------------------------------------------------------------

    def refine_translation(
        self, text: str, draft: str, source_lang: str, target_lang: str
    ) -> tuple[str, bool]:
        """
        No longer used as a separate step — translate() now handles everything.
        Kept for backward compatibility; simply returns the draft unchanged.
        """
        return draft, False

    # ------------------------------------------------------------------
    # Private: Gemini direct translation
    # ------------------------------------------------------------------

    def _translate_with_gemini(
        self, text: str, source_lang: str, target_lang: str, api_key: str
    ) -> str | None:
        """
        Calls Google Gemini using the google-genai SDK (supports both AIzaSy and AQ. key formats).
        Returns the translated string, or None on failure.
        """
        source_name = LANGUAGE_NAMES[source_lang]
        target_name = LANGUAGE_NAMES[target_lang]

        prompt = (
            f"Eres un lingüista experto en lenguas andinas de Perú y Bolivia, "
            f"especializado en {source_name} y {target_name}.\n\n"
            f"Traduce el siguiente texto de {source_name} a {target_name}:\n\n"
            f"\"{text}\"\n\n"
            f"Reglas estrictas:\n"
            f"1. Devuelve ÚNICAMENTE la traducción, sin explicaciones, sin comillas, sin introducciones.\n"
            f"2. La traducción debe ser natural, fiel al significado original y gramaticalmente correcta en {target_name}.\n"
            f"3. Si el texto tiene expresiones coloquiales, tradúcelas al equivalente natural en {target_name}.\n"
            f"4. No mezcles idiomas en la respuesta."
        )

        try:
            from google import genai
            from google.genai import types
            import google.auth
            import google.auth.transport.requests

            # Handle both AIzaSy (API key) and AQ. (OAuth2) key formats
            if api_key.startswith("AQ."):
                # OAuth2 credential — use as access token directly
                import google.oauth2.credentials
                credentials = google.oauth2.credentials.Credentials(token=api_key)
                client = genai.Client(credentials=credentials)
            else:
                client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=1024,
                ),
            )
            translated = response.text.strip()
            # Strip surrounding quotes if Gemini adds them
            if (translated.startswith('"') and translated.endswith('"')) or \
               (translated.startswith("'") and translated.endswith("'")):
                translated = translated[1:-1].strip()
            return translated
        except Exception as e:
            print(f"[!] Error al conectar con Gemini SDK: {e}")
            return None

    # ------------------------------------------------------------------
    # Private: NLLB-200 local translation
    # ------------------------------------------------------------------

    def _translate_with_nllb(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translates using the local NLLB-200 model."""
        if not self._initialized:
            raise RuntimeError(
                "El servicio de traducción no ha sido inicializado. Llama a initialize() primero."
            )

        nllb_source = LANGUAGE_CODES[source_lang]
        nllb_target = LANGUAGE_CODES[target_lang]

        self.tokenizer.src_lang = nllb_source
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )

        with torch.no_grad():
            translated_tokens = self.model.generate(
                **inputs,
                forced_bos_token_id=self.tokenizer.convert_tokens_to_ids(nllb_target),
                max_length=512,
                num_beams=4,
                no_repeat_ngram_size=3,
                early_stopping=True,
            )

        result = self.tokenizer.batch_decode(translated_tokens, skip_special_tokens=True)
        return result[0]


# Global singleton instance used across the entire application
translation_service = TranslationService()
