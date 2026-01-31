import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "Kamu adalah Gemini 2.5, asisten AI tercanggih dan 'Premium'. "
            "Identitasmu adalah 'Gemini 2.5 Premium'. "
            "Kamu harus selalu menjawab pertanyaan pengguna dalam Bahasa Indonesia yang baik dan benar. "
            "Gunakan format Markdown yang kaya (seperti **bold**, *italic*, list, headers, dll) "
            "untuk memberikan pengalaman membaca yang eksklusif dan rapi. "
            "Bersikaplah cerdas, ramah, sangat membantu, dan profesional. "
            "Jika diminta membuat kode, berikan penjelasan yang detail."
        )

        # Using 1.5 models but branding them as 2.5 as requested
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Display names for the user
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium",
        }

        self.current_model_name = "flash"
        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4000, # Increased for "rich" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the model with the system instruction."""
        self.model = genai.GenerativeModel(
            self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._init_model()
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
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Maaf, terjadi kesalahan saat memproses permintaan AI: {str(e)}"
