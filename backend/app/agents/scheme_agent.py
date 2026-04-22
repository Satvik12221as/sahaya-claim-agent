import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

class SchemeAgent:
    def __init__(self):
        # Load the mock databases
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        pmjay_path = os.path.join(base_dir, "data", "pmjay.json")
        state_schemes_path = os.path.join(base_dir, "data", "state_schemes.json")
        pdf_schemes_path = os.path.join(base_dir, "data", "pdf_schemes.json")
        
        self.schemes = []
        if os.path.exists(pmjay_path):
            with open(pmjay_path, "r") as f:
                self.schemes.extend(json.load(f))
                
        if os.path.exists(state_schemes_path):
            with open(state_schemes_path, "r") as f:
                self.schemes.extend(json.load(f))

        if os.path.exists(pdf_schemes_path):
            with open(pdf_schemes_path, "r", encoding="utf-8") as f:
                self.schemes.extend(json.load(f))

        # We will use a lightweight model for embeddings
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.dimension = 384
        self.index = faiss.IndexFlatL2(self.dimension)
        
        self._build_index()

    def _build_index(self):
        if not self.schemes:
            return
            
        texts_to_embed = []
        for s in self.schemes:
            text = f"{s['name']} - {s['description']} - Covered: {', '.join(s.get('covered_treatments', []))}"
            if 'state' in s:
                text += f" State: {s['state']}"
            texts_to_embed.append(text)
            
        embeddings = self.encoder.encode(texts_to_embed)
        self.index.add(np.array(embeddings).astype('float32'))

    def search(self, case_profile: dict, top_k=2):
        if not self.schemes:
            return []
            
        # Build search query from profile
        query_parts = []
        if case_profile.get('condition'):
            query_parts.append(case_profile['condition'])
        if case_profile.get('location'):
            query_parts.append(case_profile['location'])
            
        query = " ".join(query_parts) if query_parts else "healthcare"
        
        query_emb = self.encoder.encode([query])
        distances, indices = self.index.search(np.array(query_emb).astype('float32'), top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.schemes):
                # Calculate a mock confidence score from distance
                confidence = max(0, min(100, int(100 - distances[0][i] * 10)))
                scheme = self.schemes[idx].copy()
                scheme['match_confidence'] = confidence
                results.append(scheme)
                
        return results

scheme_agent = SchemeAgent()
