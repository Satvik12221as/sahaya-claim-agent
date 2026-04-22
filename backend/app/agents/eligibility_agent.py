import json
from app.core.llm import llm_client

class EligibilityAgent:
    def __init__(self):
        self.system_prompt = """
        You are an Eligibility Validation Agent for the Sahaaya Claim Agent.
        The user wants to claim a specific healthcare scheme.
        You will receive the user's intent profile and the details of a recommended scheme.
        
        Determine if they are eligible based on the scheme criteria and user info.
        If more info is needed, you can state that.
        
        Output valid JSON with the following fields:
        - "status": "Eligible", "Not Eligible", or "Uncertain"
        - "confidence_score": integer (0 to 100)
        - "reason": brief explanation
        - "questions_to_ask": list of strings (if uncertain, what to ask next)
        """

    def validate(self, case_profile: dict, scheme_details: dict) -> dict:
        prompt_data = {
            "user_profile": case_profile,
            "scheme_rules": scheme_details
        }
        
        response = llm_client.generate_response(
            system_prompt=self.system_prompt,
            user_message=json.dumps(prompt_data),
            response_format="json_object"
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to parse eligibility"}

eligibility_agent = EligibilityAgent()
