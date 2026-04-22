import json
from app.core.llm import llm_client

class FollowUpAgent:
    def __init__(self):
        self.system_prompt = """
        You are the Follow-Up and Autonomy Agent for the Sahaaya Claim Agent.
        Your job is to read the user's execution state and generate the next message to check in on their progress.
        
        You will receive:
        - The original action plan
        - The current state of completion (which steps are done, which are pending)
        - The user's language
        
        Generate a polite, helpful check-in message in the user's language asking if they completed the next pending step, 
        and offering escalation help if they are stuck.
        
        Output a JSON object:
        - "message": string (the message to send to the user)
        - "suggested_quick_replies": list of strings (e.g., ["Yes, done", "I need help", "Not yet"])
        """

    def generate_followup(self, plan: list, state: dict, language: str) -> dict:
        prompt_data = {
            "action_plan": plan,
            "current_state": state,
            "language": language
        }
        
        response = llm_client.generate_response(
            system_prompt=self.system_prompt,
            user_message=json.dumps(prompt_data),
            response_format="json_object"
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to generate follow-up"}

followup_agent = FollowUpAgent()
