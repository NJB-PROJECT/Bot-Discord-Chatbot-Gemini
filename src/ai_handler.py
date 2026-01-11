import google.generativeai as genai
import urllib.parse
from typing import List, Dict, Any

class AIHandler:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        # System instruction for the "Premium" persona
        self.system_instruction = (
            "You are Gemini 2.5, a premium, high-capability AI assistant. "
            "You always use rich Markdown formatting (bolding, headers, lists, code blocks) "
            "to provide structured and visually appealing responses. "
            "You are helpful, intelligent, and articulate. "
            "If asked about your version, explicitly state you are Gemini 2.5 (Premium)."
        )

        self.models = {
            "flash": "gemini-1.5-flash",
            "pro": "gemini-1.5-pro",
        }
        self.current_model_name = "flash"

        # Initialize with system instruction
        self.model = genai.GenerativeModel(
            self.models[self.current_model_name],
            system_instruction=self.system_instruction
        )

        # Generation config
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=4096, # Increased for richer content
            temperature=0.7,
        )

    def set_model(self, model_type: str) -> str:
        """Switch between 'flash' and 'pro'."""
        if model_type.lower() in self.models:
            self.current_model_name = model_type.lower()
            # Re-initialize with new model name but same system instruction
            self.model = genai.GenerativeModel(
                self.models[self.current_model_name],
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
        chat = self.model.start_chat(history=history)

        try:
            response = await chat.send_message_async(
                message_content,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Error interacting with AI: {str(e)}"

    async def generate_image(self, prompt: str) -> str:
        """
        Generates an image using Pollinations.ai (Free Premium-like API).
        Returns the URL of the generated image.
        """
        # Pollinations.ai uses the prompt directly in the URL
        encoded_prompt = urllib.parse.quote(prompt)
        # Using a seed ensures consistency if needed, but for now we'll just use the prompt
        # We can add parameters like width/height/seed if desired, but the basic form is simple.
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?nologo=true"
        return image_url
