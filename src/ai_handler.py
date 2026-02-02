import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # User requested "Gemini 2.5". We map this to the actual available models.
        # "Flash Lite" -> gemini-1.5-flash
        # "Pro Premium" -> gemini-1.5-pro
        self.model_map = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium"
        }

        self.current_model_key = "flash"

        # System instruction for the premium persona and Indonesian language
        self.system_instruction = (
            "Anda adalah Gemini 2.5, asisten AI premium yang sangat cerdas dan canggih. "
            "Anda selalu menjawab dalam Bahasa Indonesia yang baik, sopan, dan kaya (rich format). "
            "Gunakan Markdown (bold, italic, lists, blocks) untuk mempercantik jawaban anda. "
            "Jika pengguna meminta fitur premium, jelaskan bahwa anda adalah model tertinggi yang tersedia."
        )

        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for "Rich" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initialize the GenerativeModel with the current selection."""
        model_name = self.model_map[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.model_map:
            self.current_model_key = model_type.lower()
            self._init_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.model_map.keys())}")

    def get_current_model_name(self) -> str:
        return self.display_names[self.current_model_key]

    def get_current_model_key(self) -> str:
        return self.current_model_key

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
            return f"Maaf, terjadi kesalahan pada sistem AI: {str(e)}"
