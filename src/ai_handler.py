import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Internal mapping to actual API models
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Display names for the "Premium" feel requested by user
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium"
        }

        self.current_model_key = "flash"

        # System instruction for Persona and Language
        self.system_instruction = """Anda adalah Gemini 2.5 Premium, asisten AI canggih di Discord.
Panduan Interaksi:
1.  **Bahasa**: Wajib menjawab menggunakan Bahasa Indonesia yang baik dan gaul (santai tapi sopan).
2.  **Format**: Gunakan Markdown secara maksimal. Gunakan **bold** untuk poin penting, *italic* untuk penekanan, dan code blocks untuk kode. Gunakan Emoji 🤖✨🚀 untuk membuat pesan terlihat hidup.
3.  **Kepribadian**: Anda cerdas, cepat, dan sangat membantu. Anda memiliki memori tentang percakapan sebelumnya.
4.  **Fitur**: Jika user meminta gambar, ingatkan mereka bisa menggunakan perintah `/imagine`.
"""

        # Initialize model
        self._load_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

    def _load_model(self):
        """Helper to load/reload model with current settings."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_key],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_key = model_type.lower()
            self._load_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        return self.display_names[self.current_model_key]

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        """
        # Create a chat session with history
        chat = self.model.start_chat(history=history)

        try:
            # Send the new message
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Error interacting with AI: {str(e)}"
