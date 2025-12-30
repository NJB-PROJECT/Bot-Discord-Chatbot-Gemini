import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # User requested "Gemini 2.5". Currently, 1.5 Pro/Flash are the latest production models.
        # We map "Lite" to Flash and "Premium" to Pro.
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "You are a highly advanced, premium AI assistant. "
            "Your name is Jules (or whatever the bot name is). "
            "You provide rich, detailed, and polite responses. "
            "You act as a 'Premium' service, meaning you use complex vocabulary where appropriate, "
            "format your answers beautifully using Discord Markdown (bold, italics, lists, code blocks), "
            "and always ensure high accuracy. "
            "If the user speaks Indonesian, reply in Indonesian. Default to the user's language. "
            "You have access to previous conversation history."
        )

        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "rich" content
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            # Re-initialize model with the new model name but same system instruction
            self.model = genai.GenerativeModel(
                model_name=self.models[self.current_model_name],
                system_instruction=self.system_instruction
            )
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
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Error interacting with AI: {str(e)}"
