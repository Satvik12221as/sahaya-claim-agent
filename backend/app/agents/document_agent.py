import pytesseract
from PIL import Image
import os
import json
from app.core.llm import llm_client

# Note: On Windows, pytesseract requires the executable path if not in PATH.
# Example: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class DocumentAgent:
    def __init__(self):
        self.system_prompt = """
        You are a Document Validation Agent for the Sahaaya Claim Agent.
        You will be provided with the raw OCR text extracted from an uploaded document image, 
        along with the type of document it is supposed to be (e.g., Aadhaar, Ration Card).
        
        Determine if the document is valid, complete, and legible.
        Output a JSON object with:
        - "is_valid": boolean
        - "document_type_detected": string
        - "extracted_key_info": dict (e.g., {"name": "...", "id_number": "..."})
        - "gap_report": string (If invalid or missing info, explain what is missing)
        """

    def process_image(self, image_path: str, expected_type: str) -> dict:
        try:
            image = Image.open(image_path)
            # Use Tesseract to do OCR on the image
            ocr_text = pytesseract.image_to_string(image)
        except Exception as e:
            return {"error": f"OCR Failed: {str(e)}. (Ensure Tesseract is installed)"}

        prompt_data = {
            "expected_document_type": expected_type,
            "raw_ocr_text": ocr_text
        }

        response = llm_client.generate_response(
            system_prompt=self.system_prompt,
            user_message=json.dumps(prompt_data),
            response_format="json_object"
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to parse document validation result"}

document_agent = DocumentAgent()
