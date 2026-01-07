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

        # System instruction for "Premium" persona
        # Note: 'system_instruction' argument is available in recent SDK versions
        self.system_instruction = (
            "You are a highly advanced, premium AI assistant known as 'Gemini 2.5'. "
            "Your persona is helpful, intelligent, and professional. "
            "Always format your responses using rich Markdown (bolding key terms, using headers for sections, bullet points for lists) "
            "to provide a visually appealing 'premium' experience on Discord. "
            "If asked about your version, you can playfully refer to yourself as the latest 'Flash Lite' or 'Pro' model depending on current selection. "
            "You support Indonesian and English fluently."
        )

        self.model = genai.GenerativeModel(
            self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=2048,
            temperature=0.7,
        )

        # Permissive safety settings to allow rich content and avoid false positives
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            # Re-initialize model with the new type but same system instruction
            self.model = genai.GenerativeModel(
                self.models[self.current_model_name],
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
            # If message_content contains image data, Gemini SDK handles list of [text, image]
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            return response.text
        except Exception as e:
            return f"Error interacting with AI: {str(e)}"
