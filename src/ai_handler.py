import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

# System instruction for the "Premium" persona
SYSTEM_PROMPT = """You are **Gemini 2.5**, a highly advanced, premium AI assistant.
Your persona is sophisticated, helpful, and extremely knowledgeable.
You are "Rich" and "Premium" in your responses, meaning you use Markdown formatting effectively (bolding, lists, code blocks, tables) to make your output visually appealing and easy to read.
You identify strictly as "Gemini 2.5".
Even though you are running on a discord bot, you maintain a professional yet engaging tone.
If asked about your version, you are Gemini 2.5 Flash Lite or Gemini 2.5 Pro Premium depending on the current setting.
"""

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Mapping internal IDs to user-facing premium branding
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }

        self.branding = {
            "flash": "Gemini 2.5 Flash Lite",
            "pro": "Gemini 2.5 Pro Premium"
        }

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096,
            temperature=0.7,
        )

    def get_model_name(self, model_key: str = "flash") -> str:
        """Returns the branded name."""
        return self.branding.get(model_key, self.branding["flash"])

    async def generate_response(self, history: List[Dict[str, Any]], message_content: Any, model_key: str = "flash") -> str:
        """
        Generates a response based on history and new content.
        message_content can be string (text) or list (multimodal).
        model_key determines which model to use for this specific request.
        """
        target_model_name = self.models.get(model_key, self.models["flash"])

        # Initialize model for this request to ensure thread safety/concurrency
        model = genai.GenerativeModel(
            target_model_name,
            system_instruction=SYSTEM_PROMPT
        )

        chat = model.start_chat(history=history)

        try:
            # Send the new message
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            # Simple error string return, handled by caller
            return f"Error interacting with AI: {str(e)}"
