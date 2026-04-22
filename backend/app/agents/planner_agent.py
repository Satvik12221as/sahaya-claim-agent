import json
from app.core.llm import llm_client

class PlannerAgent:
    def __init__(self):
        self.system_prompt = """
        You are the Action Planning Agent for the Sahaaya Claim Agent system.
        Based on the user's intent, the selected scheme, their eligibility status, and their uploaded documents,
        generate a structured, executable action plan.
        
        CRITICAL: If the user's 'language_detected' in the intent is Hindi, the 'description' and 'communication_draft' MUST be in Hindi. If English, use English.
        
        Output a JSON object with a single key "plan" containing an array of step objects.
        Each step object MUST have:
        - "step": string (title of the action, e.g. "Visit Hospital", "Send Inquiry Message")
        - "description": string (detailed instructions in the user's language)
        - "options": list of strings (e.g. ["Walk-in", "WhatsApp", "Online Form"])
        - "priority": "high", "medium", or "low"
        - "auto_executable": boolean (true if the agent can do it for them, like sending WhatsApp/Email; false if the user must physically do it)
        - "communication_draft": string (If auto_executable is true, provide the draft message in the user's language. If false, leave null)
        """

    def generate_plan(self, intent: dict, scheme: dict, eligibility: dict, documents: list) -> dict:
        prompt_data = {
            "intent": intent,
            "selected_scheme": scheme,
            "eligibility_status": eligibility,
            "uploaded_documents": documents
        }
        
        response = llm_client.generate_response(
            system_prompt=self.system_prompt,
            user_message=json.dumps(prompt_data),
            response_format="json_object"
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to parse action plan"}

planner_agent = PlannerAgent()
