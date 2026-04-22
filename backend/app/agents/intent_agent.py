import json
from app.core.llm import llm_client

class IntentAgent:
    def __init__(self):
        self.system_prompt = """
        You are an Intent Extraction Agent for the Sahaaya Claim Agent system.
        Your job is to read messy, multilingual user input (especially Hindi or English) and extract a structured case profile.
        
        Extract the following fields if possible, or leave them null if not found:
        - "location": (string) State, city, or district mentioned.
        - "condition": (string) Type of treatment or medical condition needed.
        - "urgency": (string) "high", "medium", or "low" based on the text.
        - "income_hint": (string) Any hints about income like "low", "bpl", "garib", or actual amounts.
        - "language_detected": (string) The primary language the user is speaking (e.g., "Hindi", "English").
        
        Output valid JSON only.
        """

    def process(self, user_input: str) -> dict:
        response = llm_client.generate_response(
            system_prompt=self.system_prompt,
            user_message=user_input,
            response_format="json_object"
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to parse intent"}

intent_agent = IntentAgent()
