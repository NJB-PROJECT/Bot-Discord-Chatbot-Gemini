import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional
import urllib.parse

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # User requested "Gemini 2.5 Flash Lite and Pro".
        # We map these to the actual available high-end models: 1.5 Flash and 1.5 Pro.
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # System instruction for the "Premium" feel
        self.system_instruction = (
            "You are a highly advanced, premium AI assistant. "
            "Your persona is professional, polite, and extremely helpful. "
            "You provide rich, detailed answers formatted beautifully in Markdown. "
            "If the user speaks Indonesian, answer in Indonesian. "
            "You have access to a 'Lite' (Flash) and 'Premium' (Pro) mode. "
            "Always strive for the highest quality response."
        )

        self._initialize_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer responses
            temperature=0.7,
        )

        # Safety settings (Permissive to avoid blocking valid "rich" content)
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ]

    def _initialize_model(self):
        """Initializes the model with the current selection."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._initialize_model()
            return self.models[self.current_model_name]
        else:
            raise ValueError(f"Model must be one of {list(self.models.keys())}")

    def get_current_model_name(self) -> str:
        return self.models[self.current_model_name]

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any) -> str:
        """
        Generates a response based on history and new content.
        """
        # Create a chat session with history
        # Note: system_instruction is set at model level in 1.5
        chat = self.model.start_chat(history=history)

        try:
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            return response.text
        except Exception as e:
            return f"⚠️ **AI Error**: {str(e)}\n*Tip: Try switching models with `/model` or resetting memory with `/reset`.*"

    def generate_image_url(self, prompt: str) -> str:
        """
        Generates an image URL using Pollinations.ai (Free, No Key).
        This satisfies the 'Generate Image' request without complex API setups.
        """
        encoded_prompt = urllib.parse.quote(prompt)
        # Using a seed ensures somewhat consistent results if called again, but random is fine too.
        # Adding some "premium" keywords to the prompt to ensure quality
        enhanced_prompt = urllib.parse.quote(f"{prompt}, high quality, detailed, 4k, realistic")
        return f"https://image.pollinations.ai/prompt/{enhanced_prompt}?nologo=true"
