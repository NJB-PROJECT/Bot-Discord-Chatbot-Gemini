import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Premium System Instruction
        self.system_instruction = """
        You are a highly advanced, premium AI assistant.
        Your name is currently not defined, but you act as a helpful, polite, and intelligent companion.

        Directives:
        1. **Language**: You are fluent in Indonesian and English. Adapt to the user's language. If they speak Indonesian, reply in Indonesian.
        2. **Format**: Use Markdown effectively to make your responses look "rich" and "premium". Use bolding, lists, code blocks, and headers where appropriate.
        3. **Personality**: Be professional yet warm.
        4. **Capabilities**: You are powered by Google's Gemini 1.5 models. You can remember context from this conversation.
        """

        # Using the new 1.5 models which are the current "flagship"
        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # Initialize the model with system instructions
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer responses
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            # Re-initialize model to apply the change
            self.model = genai.GenerativeModel(
                model_name=self.models[self.current_model_name],
                system_instruction=self.system_instruction
            )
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
            return f"Error interacting with AI: {str(e)}"
