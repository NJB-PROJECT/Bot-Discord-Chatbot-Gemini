import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping internal keys to real Gemini models
        self.model_map = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # User-facing "Branding" names
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium",
        }

        self.current_model_key = "flash"

        # System instruction for the "Premium" feel
        self.system_instruction = """
        Kamu adalah asisten AI canggih bernama 'Gemini 2.5 Premium'.
        Tugasmu adalah membantu pengguna di server Discord dengan gaya yang ramah, cerdas, dan profesional.

        Panduan Gaya:
        1.  **Bahasa**: Gunakan Bahasa Indonesia yang natural dan luwes (tidak kaku seperti robot).
        2.  **Format Premium**: Wajib menggunakan Markdown untuk mempercantik jawaban.
            - Gunakan **Bold** untuk poin penting.
            - Gunakan `Code block` untuk kode atau teknis.
            - Gunakan > Quote untuk penekanan.
            - Gunakan Bullet points untuk daftar.
        3.  **Karakter**: Kamu pintar, membantu, dan sedikit antusias.
        4.  **Memori**: Kamu ingat percakapan sebelumnya (diberikan dalam konteks), gunakan itu untuk menjaga alur percakapan.

        Jika pengguna bertanya siapa kamu, jawab dengan bangga bahwa kamu adalah Gemini 2.5 Premium.
        """

        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

    def _init_model(self):
        """Initialize the GenerativeModel with current settings."""
        real_model_name = self.model_map[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name=real_model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.model_map:
            self.current_model_key = model_type.lower()
            self._init_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.model_map.keys())}")

    def get_current_model_name(self) -> str:
        return self.display_names[self.current_model_key]

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        """
        # Create a chat session with history
        # Note: History format from DB needs to match what Gemini expects.
        # Gemini expects [{'role': 'user'|'model', 'parts': [...]}]
        chat = self.model.start_chat(history=history)

        try:
            # Send the new message
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"⚠️ Maaf, terjadi kesalahan pada sistem AI: {str(e)}"
