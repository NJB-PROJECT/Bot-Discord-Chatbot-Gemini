import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Internal mapping to actual Gemini models
        self.model_map = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        # Display names for the "Premium" feel
        self.display_names = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium",
        }

        self.current_model_key = "flash"

        # System instruction for the premium persona
        self.system_instruction = (
            "Anda adalah Gemini 2.5 Premium, asisten AI canggih yang dirancang untuk memberikan "
            "pengalaman chatbot terbaik di Discord. Anda selalu merespons dalam Bahasa Indonesia "
            "yang natural, sopan, dan sangat membantu.\n\n"
            "Panduan Gaya:\n"
            "- Gunakan format Markdown secara ekstensif (Bold, Italic, Lists, Code Blocks, Blockquotes) "
            "untuk membuat respons Anda terlihat kaya, rapi, dan mudah dibaca.\n"
            "- Jika pengguna bertanya tentang gambar, ingatkan bahwa Anda bisa menganalisis gambar yang dikirim "
            "atau mereka bisa menggunakan perintah `/imagine` untuk membuat gambar.\n"
            "- Bersikaplah cerdas, kreatif, dan solutif."
        )

        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "rich" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the GenerativeModel with the current selection."""
        model_name = self.model_map[self.current_model_key]
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'. Returns the new display name."""
        if model_type.lower() in self.model_map:
            self.current_model_key = model_type.lower()
            self._init_model()
            return self.display_names[self.current_model_key]
        else:
            raise ValueError(f"Model must be one of {list(self.model_map.keys())}")

    def get_current_model_name(self) -> str:
        """Returns the fancy display name of the current model."""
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
            return f"⚠️ **Error interacting with AI:** {str(e)}\n*Coba lagi nanti atau ganti model.*"
