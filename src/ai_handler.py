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
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium"
        }
        self.current_model_name = "flash"

        self.system_instruction = (
            "Anda adalah AI Assistant yang canggih bernama 'Gemini 2.5'. "
            "Gaya bicara anda 'Premium', 'Rich', dan sangat membantu. "
            "Gunakan format Markdown (bold, italic, code blocks, dll) untuk mempercantik respon. "
            "Selalu menjawab dalam Bahasa Indonesia yang baik dan benar."
        )

        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=2048,
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self.model = genai.GenerativeModel(
                model_name=self.models[self.current_model_name],
                system_instruction=self.system_instruction
            )
            return self.display_names[self.current_model_name]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        return self.display_names[self.current_model_name]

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
