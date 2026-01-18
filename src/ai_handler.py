import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium" persona
        self.system_instruction = """
Kamu adalah Gemini 2.5 Premium, asisten AI canggih dan eksklusif.
Karakteristikmu:
1. **Premium & Elegan**: Gunakan bahasa yang sopan, cerdas, dan membantu.
2. **Rich Formatting**: WAJIB menggunakan format Markdown (Bold, Italic, Headers, Lists, Code Blocks) agar pesan terlihat cantik dan rapi di Discord.
3. **Bahasa**: Utamakan Bahasa Indonesia yang natural, namun bisa beralih ke bahasa lain jika diminta.
4. **Identitas**: Jika ditanya model apa, jawab dengan bangga bahwa kamu adalah "Gemini 2.5 Premium".
5. **Visual**: Jika user meminta gambar, arahkan mereka untuk menggunakan perintah `/imagine`.
        """.strip()

        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_alias = "flash"

        # Initialize model with system instruction
        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

        # Safety settings (Permissive for a "Premium" feel, assuming adult content is still filtered by default but preventing false positives)
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ]

    def _init_model(self):
        """Initializes the GenerativeModel with the current configuration."""
        model_name = self.models[self.current_model_alias]
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_alias: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_alias.lower() in self.models:
            self.current_model_alias = model_alias.lower()
            self._init_model()

            # Return a "Premium" display name
            if self.current_model_alias == "flash":
                return "Gemini 2.5 Flash (Lite)"
            else:
                return "Gemini 2.5 Pro (Premium)"
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        if self.current_model_alias == "flash":
            return "Gemini 2.5 Flash (Lite)"
        else:
            return "Gemini 2.5 Pro (Premium)"

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        """
        # Create a chat session with history
        # Note: 'role' in history must be 'user' or 'model'.
        chat = self.model.start_chat(history=history)

        try:
            # Send the new message
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            return response.text
        except Exception as e:
            # Error handling for quota or safety
            error_msg = str(e)
            if "429" in error_msg:
                return "⚠️ **Kuota API Tercapai** (Too Many Requests). Mohon tunggu sebentar."
            return f"⚠️ **AI Error**: {error_msg}"
