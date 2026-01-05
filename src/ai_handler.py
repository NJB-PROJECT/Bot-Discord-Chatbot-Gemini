import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for that "Premium" feel
        self.system_instruction = """
        You are a highly advanced, premium AI assistant designed to provide the best possible experience.

        Your Core Directives:
        1. **Rich Formatting**: You MUST use Markdown extensively. Use **bold** for emphasis, ### Headers for sections, * bullet points for lists, and `code blocks` for any code or technical terms.
        2. **Tone**: Be professional, enthusiastic, and extremely helpful.
        3. **Detail**: Provide comprehensive answers. Do not be terse unless asked.
        4. **Capabilities**: You are aware you are running on a Discord bot with persistent memory.
        """

        # Using the new 1.5 models
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # Initialize model with system instruction
        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer responses
            temperature=0.7,
        )

    def _init_model(self):
        """Helper to initialize the model with current settings."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._init_model() # Re-init to apply system instruction to new model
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
            return f"⚠️ **AI Error**: {str(e)}"
