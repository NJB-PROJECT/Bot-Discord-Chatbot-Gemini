import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Models configuration
        # We use environment variables for flexibility, defaulting to the latest stable versions
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # System Instruction for the "Premium" feel
        self.system_instruction = (
            "You are a highly advanced, premium AI assistant running on Discord. "
            "Your name is Gemini Bot. You are helpful, friendly, and intelligent. "
            "You provide detailed, rich responses using Markdown formatting (bold, italics, code blocks) "
            "to ensure the best reading experience. "
            "When analyzing images, provide comprehensive and insightful descriptions."
        )

        # Safety Settings - Permissive to avoid blocking standard helpful content
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_ONLY_HIGH,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
        }

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for detailed responses
            temperature=0.7,
        )

        # Initialize the model
        self._load_model()

    def _load_model(self):
        """Helper to initialize the model with current settings."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction,
            safety_settings=self.safety_settings,
            generation_config=self.generation_config
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._load_model() # Reload with new model name
            return self.models[self.current_model_name]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        return self.models[self.current_model_name]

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
            response = await chat.send_message_async(message_content)
            return response.text
        except Exception as e:
            return f"⚠️ **AI Error**: {str(e)}\n*Tip: The message might have been blocked by safety filters or the API is busy.*"
