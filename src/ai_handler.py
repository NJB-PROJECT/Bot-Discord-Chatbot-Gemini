import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping internal keys to real models
        self.models_map = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Branding names for the user
        self.display_names = {
            "flash": "Gemini 2.5 Lite (Flash)",
            "pro": "Gemini 2.5 Premium (Pro)",
        }

        self.current_model_key = "flash"

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "Kamu adalah Gemini 2.5, asisten AI premium yang sangat canggih dan pintar. "
            "Kamu selalu menjawab dalam Bahasa Indonesia yang natural dan ramah (kecuali diminta bahasa lain). "
            "Gunakan format Markdown yang kaya (seperti **bold**, ## Headers, - Lists, `code`) agar jawabanmu terlihat rapi, profesional, dan mudah dibaca. "
            "Kamu memiliki konteks ingatan dari percakapan sebelumnya, jadi jawablah dengan nyambung."
        )

        # Initialize the model
        self._load_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer responses
            temperature=0.7,
        )

        # Permissive safety settings to prevent blocking mostly harmless content
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ]

    def _load_model(self):
        """Helper to re-initialize model with current settings."""
        real_model_name = self.models_map[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name=real_model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models_map:
            self.current_model_key = model_type.lower()
            self._load_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.models_map.keys())}")

    def get_current_model_name(self) -> str:
        return self.display_names[self.current_model_key]

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        """
        # Create a chat session with history
        # Note: Google's Python SDK for 'start_chat' usually keeps history in memory for that object.
        # Since we are managing history manually (via SQLite) and passing it in,
        # we start a new chat session with the loaded history each time.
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
            # Handle blocking or other errors gracefully
            return f"⚠️ Maaf, terjadi kesalahan pada AI: {str(e)}"
