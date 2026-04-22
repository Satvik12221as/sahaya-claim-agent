import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class GroqClient:
    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY environment variable is not set")
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = "llama-3.1-8b-instant" # Can switch to llama-3.3-70b-versatile or others

    def generate_response(self, system_prompt: str, user_message: str, response_format=None) -> str:
        """Generates a text response from Groq."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.1,
        }
        
        if response_format == "json_object":
            kwargs["response_format"] = {"type": "json_object"}
            
        completion = self.client.chat.completions.create(**kwargs)
        return completion.choices[0].message.content

llm_client = GroqClient()
