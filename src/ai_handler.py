import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium Persona"
        self.system_instruction = (
            "Kamu adalah Gemini 2.5, asisten AI premium. "
            "Jawablah selalu dalam Bahasa Indonesia. "
            "Gunakan format Markdown yang kaya (bold, italic, lists, code blocks) "
            "untuk memberikan pengalaman membaca yang sangat nyaman dan premium."
        )

        # Mapping internal keys to actual Google models
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Mapping internal keys to "Brand" names requested by user
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Premium Pro"
        }

        self.current_model_key = "flash"
        self._load_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for richer responses
            temperature=0.7,
        )

    def _load_model(self):
        """Initializes the GenerativeModel with the current system instruction."""
        model_name = self.models[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_key = model_type.lower()
            self._load_model() # Re-init model to apply system instruction to new model type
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
        # Note: system_instruction is passed at model init, so it persists here
        chat = self.model.start_chat(history=history)

        try:
            # Send the new message
            # If message_content contains image data, Gemini SDK handles list of [text, image]
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Error interacting with AI: {str(e)}"
