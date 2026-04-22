import os
import json
from pypdf import PdfReader
from tqdm import tqdm
from groq import Groq
from dotenv import load_dotenv

# Load env variables to get GROQ_API_KEY
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(base_dir, ".env"))

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Paths to the PDFs
pdf_files = [
    os.path.join(os.path.dirname(base_dir), "Healthcare Schemes for Patients in India (Central, State, and NGO Private) – 2026 Overview.pdf"),
    os.path.join(os.path.dirname(base_dir), "Healthcare Schemes for Patients in India – All States and Union Territories (2026).pdf")
]

output_file = os.path.join(base_dir, "app", "data", "pdf_schemes.json")

SYSTEM_PROMPT = """
You are a helpful AI data extraction assistant.
Extract all healthcare schemes from the provided text and output them as a JSON array of objects.
Each object MUST adhere to this exact structure:
{
    "scheme_id": "A unique string ID, e.g. SCHEME_001",
    "name": "Name of the scheme",
    "state": "State name or 'National'",
    "description": "Brief description",
    "coverage_limit": "Number representing monetary limit, or 0 if unknown",
    "eligibility_criteria": {
        "income_limit_max": "Number, or 0 if unknown",
        "ration_card_required": true/false,
        "ration_card_colors": ["color1", "color2"] or [],
        "aadhaar_required": true/false,
        "state_resident": "State name or null"
    },
    "required_documents": ["doc1", "doc2"],
    "covered_treatments": ["treatment1", "treatment2"],
    "helpline": "Phone number or null",
    "website": "URL or null"
}

IMPORTANT:
- ONLY output valid JSON.
- If no schemes are found in the text, output an empty array [].
- Do NOT include markdown code blocks (like ```json), just output the raw JSON array.
"""

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
    return text

def chunk_text(text, chunk_size=4000):
    words = text.split()
    chunks = []
    current_chunk = []
    current_len = 0
    
    for word in words:
        current_chunk.append(word)
        current_len += len(word) + 1
        if current_len >= chunk_size:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            current_len = 0
            
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks

def process_chunk_with_groq(chunk):
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Extract healthcare schemes from the following text:\n\n{chunk}"}
            ],
            temperature=0.0
        )
        content = response.choices[0].message.content.strip()
        
        # Clean up in case the model returns markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        content = content.strip()
        
        parsed_json = json.loads(content)
        if isinstance(parsed_json, list):
            return parsed_json
        elif isinstance(parsed_json, dict):
            # Sometimes models return a single object instead of an array
            return [parsed_json]
        else:
            return []
    except Exception as e:
        print(f"Error processing chunk: {e}")
        return []

def main():
    all_schemes = []
    
    for pdf_path in pdf_files:
        if not os.path.exists(pdf_path):
            print(f"File not found: {pdf_path}")
            continue
            
        print(f"Processing {os.path.basename(pdf_path)}...")
        text = extract_text_from_pdf(pdf_path)
        
        # Adjust chunk size based on character count.
        # ~6000 chars is safe for LLM context while ensuring a complete scheme definition.
        chunks = chunk_text(text, chunk_size=6000)
        
        print(f"Split into {len(chunks)} chunks.")
        for chunk in tqdm(chunks):
            schemes = process_chunk_with_groq(chunk)
            if schemes:
                all_schemes.extend(schemes)
                
    # Basic deduplication by name
    unique_schemes = {}
    for s in all_schemes:
        name = s.get("name")
        if name and name not in unique_schemes:
            unique_schemes[name] = s
            
    final_schemes = list(unique_schemes.values())
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_schemes, f, indent=4)
        
    print(f"Successfully saved {len(final_schemes)} unique schemes to {output_file}")

if __name__ == "__main__":
    main()
