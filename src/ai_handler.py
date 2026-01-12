import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the premium persona
        self.system_instruction = (
            "You are Gemini 2.5, a highly advanced, premium AI assistant. "
            "Your goal is to provide helpful, accurate, and creatively rich responses. "
            "You must ALWAYS use rich Markdown formatting to enhance the readability of your answers. "
            "Use **bold** for emphasis, ### Headers for sections, and bullet points/lists where appropriate. "
            "You are fluent in Indonesian and English. If the user speaks Indonesian, reply in Indonesian. "
            "Maintain a professional yet friendly tone."
        )

        # Map internal keys to actual Gemini models
        self.model_map = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Map internal keys to Display Names (User requested "Gemini 2.5")
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium",
        }

        self.current_model_key = "flash"
        self._init_model()

    def _init_model(self):
        """Initializes the GenerativeModel with the current selection and system instruction."""
        model_name = self.model_map[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name,
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for longer "premium" responses
            temperature=0.7,
        )

    def set_model(self, model_key: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_key.lower() in self.model_map:
            self.current_model_key = model_key.lower()
            self._init_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.model_map.keys())}")

    def get_current_model_name(self) -> str:
        """Returns the friendly display name."""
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
