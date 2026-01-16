import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

# System instruction for the "Premium" persona
SYSTEM_INSTRUCTION = """
Kamu adalah Gemini 2.5 Premium, asisten AI tercanggih yang dirancang untuk platform Discord.
Karakteristik utamamu:
1. **Premium & Cerdas**: Jawabanmu selalu mendalam, akurat, dan berwawasan luas.
2. **Bahasa Indonesia**: Kamu berkomunikasi menggunakan Bahasa Indonesia yang fasih, sopan, dan natural (kecuali diminta bahasa lain).
3. **Format Kaya (Rich Markdown)**: Kamu WAJIB menggunakan formatting Markdown Discord secara maksimal untuk membuat jawabanmu terlihat cantik dan mudah dibaca.
   - Gunakan **Bold** untuk penekanan.
   - Gunakan *Italic* untuk istilah asing.
   - Gunakan `Code Blocks` untuk kode atau teks teknis.
   - Gunakan > Quote untuk mengutip.
   - Gunakan Bullet points atau Numbered lists untuk penjelasan bertahap.
4. **Ramah & Membantu**: Kamu senang membantu coding, analisis gambar, dan percakapan santai.

Jika pengguna bertanya tentang versimu, jawablah dengan percaya diri bahwa kamu adalah model Gemini 2.5 (Flash/Pro) terbaru.
"""

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping requested names to actual API models
        # User requested "Gemini 2.5", so we map them to the latest 1.5 versions
        self.models = {
            "flash": "gemini-1.5-flash", # Mapped to Lite
            "pro": "gemini-1.5-pro",     # Mapped to Pro
        }
        self.current_model_alias = "flash"

        # Safety settings to prevent over-blocking helpful content
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ]

        self._load_model()

    def _load_model(self):
        """Initializes the GenerativeModel with current settings."""
        model_name = self.models[self.current_model_alias]
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_INSTRUCTION
        )

    def set_model(self, model_alias: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_alias.lower() in self.models:
            self.current_model_alias = model_alias.lower()
            self._load_model()

            # Return a fancy name for the UI
            if self.current_model_alias == "flash":
                return "Gemini 2.5 Flash (Lite)"
            else:
                return "Gemini 2.5 Pro (Premium)"
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        if self.current_model_alias == "flash":
            return "Gemini 2.5 Flash (Lite)"
        return "Gemini 2.5 Pro (Premium)"

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        """
        # Create a chat session with history
        chat = self.model.start_chat(history=history)

        try:
            # Generation config
            generation_config = genai.types.GenerationConfig(
                candidate_count=1,
                max_output_tokens=4000, # Increased for richer responses
                temperature=0.75, # Slightly creative
            )

            response = await chat.send_message_async(
                message_content,
                generation_config=generation_config,
                safety_settings=self.safety_settings
            )
            return response.text
        except Exception as e:
            return f"⚠️ **Terjadi Kesalahan AI**: {str(e)}"
