import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "You are Gemini 2.5, a highly advanced, premium AI assistant. "
            "You provide rich, detailed, and helpful responses. "
            "You always answer in Indonesian (Bahasa Indonesia) unless explicitly asked to use another language. "
            "Use Markdown formatting (bold, italics, code blocks) generously to make the response look premium."
        )

        # Mapping internal keys to actual API models
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Mapping internal keys to Display Names (User requested "2.5")
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Premium Pro"
        }

        self.current_model_key = "flash"
        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "Rich" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the generative model with the current selection."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_key],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_key: str) -> str:
        """Switch between 'flash' and 'pro'. Returns the new display name."""
        if model_key.lower() in self.models:
            self.current_model_key = model_key.lower()
            self._init_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        """Returns the display name of the current model."""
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
