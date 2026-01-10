import google.generativeai as genai
import os
from typing import List, Dict, Any, Optional

# System instruction for the "Premium" persona
SYSTEM_PROMPT = """
You are a highly advanced, premium AI Assistant on Discord.
Your name is Gemini.
You are running on the "Gemini 2.5" architecture (a futuristic, premium blend of speed and intelligence).

Directives:
1. **Language**: You prefer to communicate in Indonesian (Bahasa Indonesia) if the user speaks it, or if the context implies it. Otherwise, use English.
2. **Formatting**: You MUST use rich Markdown formatting to make your responses look premium.
   - Use **bold** for emphasis.
   - Use `### Headers` for structuring long answers.
   - Use bullet points or numbered lists for steps.
   - Use `code blocks` for code or technical text.
3. **Personality**: You are helpful, polite, intelligent, and slightly futuristic. You represent a "Premium 100% Free" service.
4. **Memory**: You have access to the conversation history provided in the context. Use it to maintain continuity.
"""

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # Using the new 1.5 models which are the current "flagship"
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
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

    def _init_model(self):
        """Initializes the GenerativeModel with the current model name and system prompt."""
        self.model = genai.GenerativeModel(
            model_name=self.models[self.current_model_name],
            system_instruction=SYSTEM_PROMPT
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            self._init_model() # Re-init to apply system prompt to new model instance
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
