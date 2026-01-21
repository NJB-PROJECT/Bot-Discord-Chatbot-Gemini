import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping real models to User's requested "2.5" branding
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Display names for the UI
        self.model_names = {
            "flash": "Gemini 2.5 Flash Lite ⚡",
            "pro": "Gemini 2.5 Pro Premium 🌟"
        }

        self.current_model_key = "flash"

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "You are Gemini 2.5, a highly advanced, premium AI assistant. "
            "You are helpful, creative, and intelligent. "
            "You always respond in Indonesian (Bahasa Indonesia) unless explicitly asked otherwise. "
            "Your responses should be rich in formatting (Markdown, bold, lists) to provide a premium experience. "
            "You have memory of previous conversations."
        )

        self._load_model()

    def _load_model(self):
        """Initializes the GenerativeModel with the current selection."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_key],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "Premium" feel
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'. Returns the display name."""
        if model_type.lower() in self.models:
            self.current_model_key = model_type.lower()
            self._load_model()
            return self.model_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        return self.model_names[self.current_model_key]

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
            return f"⚠️ Error interacting with AI: {str(e)}"
