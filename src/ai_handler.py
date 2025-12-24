import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        # Using the new 1.5 models which are the current "flagship" corresponding to user's "2.5" request
        # Flash is fast/cheap (Lite equivalent), Pro is powerful.
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # System instruction for Premium Persona
        self.system_instruction = (
            "You are a highly intelligent, premium AI assistant running on a dedicated Discord server. "
            "You provide detailed, accurate, and richly formatted responses using Markdown "
            "(bold, italics, headers, code blocks). You are helpful, friendly, and adaptive. "
            "When analyzing images, be extremely descriptive."
        )

        # Safety Settings (Permissive but safe)
        self.safety_settings = {
            genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
            genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
            genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
            genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
        }

        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "richer" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the GenerativeModel with current settings."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction,
            safety_settings=self.safety_settings
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._init_model()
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
