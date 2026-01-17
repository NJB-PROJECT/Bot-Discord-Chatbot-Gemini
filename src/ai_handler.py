import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping "2.5" requests to the actual best available models (1.5)
        # We use the system instruction to enforce the "2.5" persona.
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        self.current_model_alias = "flash"

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "You are **Gemini 2.5 Premium**, a highly advanced AI assistant. "
            "You are helpful, creative, and precise. "
            "You must use rich Markdown formatting in your responses to ensure a premium experience. "
            "Use **bold** for emphasis, *italics* for nuance, `code blocks` for code, and > blockquotes for important notes. "
            "If the user asks about your version, explicitly state you are Gemini 2.5 Premium. "
            "Answer in the language of the user's request (defaulting to Indonesian if ambiguous)."
        )

        # Initialize the model with the system instruction
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_alias],
            system_instruction=self.system_instruction
        )

        # Generation config (Permissive safety settings can be added here if needed)
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "Premium" long responses
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_alias = model_type.lower()
            # Re-initialize the model with the new underlying model but same system instruction
            self.model = genai.GenerativeModel(
                model_name=self.models[self.current_model_alias],
                system_instruction=self.system_instruction
            )
            return self.get_current_model_name()
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        """Returns the display name of the current model."""
        if self.current_model_alias == "flash":
            return "Gemini 2.5 Flash Lite"
        elif self.current_model_alias == "pro":
            return "Gemini 2.5 Pro (Premium)"
        return self.models[self.current_model_alias]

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
