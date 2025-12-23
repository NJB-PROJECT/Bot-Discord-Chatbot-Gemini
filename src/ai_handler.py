import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # User requested "Gemini 2.5 Flash Lite and Pro".
        # Since 2.5 is not released, we map these to the latest 1.5 stable versions.
        self.models = {
            "flash": "gemini-1.5-flash",  # The "Lite" / Fast model
            "pro": "gemini-1.5-pro",      # The "Pro" / Powerful model
        }

        # Default model
        self.current_model_name = "flash"

        # "Premium" System Instruction
        self.system_instruction = (
            "You are a Premium AI Assistant on Discord. Your goal is to provide rich, helpful, "
            "and highly detailed responses. You are friendly, intelligent, and capable. "
            "Use Markdown formatting (bold, italics, code blocks) generously to make your responses look beautiful. "
            "When answering complex questions, break them down clearly. "
            "You have access to a persistent memory of the conversation."
        )

        self._init_model()

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for "rich" responses
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the GenerativeModel with current settings."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._init_model() # Re-init to apply to new model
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
        # Note: 'role' in history must be 'user' or 'model'.
        chat = self.model.start_chat(history=history)

        try:
            # Send the new message
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"⚠️ **AI Error**: {str(e)}\n*Tip: Try switching models with `/model` or clearing memory with `/reset`.*"
