import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Internal mapping to actual Gemini models
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Display names for the "Premium" experience
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium"
        }

        self.current_model_key = "flash"

        # System instruction for the persona
        self.system_instruction = (
            "Anda adalah Gemini 2.5, asisten AI canggih dan premium. "
            "Anda selalu menjawab dalam Bahasa Indonesia yang sopan, jelas, dan menggunakan format Markdown yang kaya "
            "(seperti **bold**, *italic*, list, code blocks) untuk memberikan pengalaman visual yang terbaik. "
            "Anda cerdas, membantu, dan memiliki memori yang baik."
        )

        # Safety settings - Permissive to prevent blocking valid "Premium" queries
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]

        self.model = self._create_model(self.models[self.current_model_key])

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for richer responses
            temperature=0.7,
        )

    def _create_model(self, model_name: str):
        """Helper to create model instance with system instruction."""
        return genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_instruction,
            safety_settings=self.safety_settings
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_key = model_type.lower()
            self.model = self._create_model(self.models[self.current_model_key])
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
            return f"Maaf, terjadi kesalahan pada AI: {str(e)}"
