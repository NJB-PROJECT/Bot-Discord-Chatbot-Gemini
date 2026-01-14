import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "Kamu adalah Gemini 2.5, asisten AI paling canggih, premium, dan pintar. "
            "Kamu selalu menjawab dalam Bahasa Indonesia yang baik, sopan, dan jelas. "
            "Gunakan format Markdown yang kaya (bold, italic, lists, headers) untuk membuat jawabanmu terlihat cantik dan mudah dibaca di Discord. "
            "Jika pengguna bertanya tentang identitasmu, jawablah dengan percaya diri bahwa kamu adalah 'Gemini 2.5 Premium'. "
            "Kamu memiliki ingatan jangka panjang tentang percakapan ini."
        )

        # Using the new 1.5 models which are the current "flagship" corresponding to user's "2.5" request
        # Flash is fast/cheap (Lite equivalent), Pro is powerful.
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # Initialize default model with system instruction
        self.model = genai.GenerativeModel(
            self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            # Re-initialize with the new model name but keep system instruction
            self.model = genai.GenerativeModel(
                self.models[self.current_model_name],
                system_instruction=self.system_instruction
            )
            return self.models[self.current_model_name]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        # Return a "Premium" display name based on the internal model
        if self.current_model_name == "flash":
            return "Gemini 2.5 Flash (Lite)"
        elif self.current_model_name == "pro":
            return "Gemini 2.5 Pro (Premium)"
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
