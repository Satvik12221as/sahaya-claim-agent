from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.agents.intent_agent import intent_agent
from app.agents.scheme_agent import scheme_agent
from app.agents.eligibility_agent import eligibility_agent
from app.agents.planner_agent import planner_agent
from app.services.map_service import map_service

app = FastAPI(title="Sahaaya Claim Agent API")

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"

class ChatResponse(BaseModel):
    intent: dict
    recommended_schemes: list

class EligibilityRequest(BaseModel):
    intent: dict
    scheme: dict

class PlanRequest(BaseModel):
    intent: dict
    scheme: dict
    eligibility: dict
    documents: list = []

class HospitalRequest(BaseModel):
    location: str
    scheme_id: str

@app.get("/")
def read_root():
    return {"message": "Welcome to Sahaaya Claim Agent API"}

@app.post("/api/chat", response_model=ChatResponse)
def process_chat(request: ChatRequest):
    # Phase 1: Intent Extraction -> Scheme Recommendation
    
    # 1. Extract Intent
    intent = intent_agent.process(request.message)
    if "error" in intent:
        raise HTTPException(status_code=400, detail="Could not process intent from message")
        
    # 2. Recommend Schemes
    schemes = scheme_agent.search(intent)
    
    return ChatResponse(
        intent=intent,
        recommended_schemes=schemes
    )

@app.post("/api/eligibility")
def check_eligibility(request: EligibilityRequest):
    result = eligibility_agent.validate(request.intent, request.scheme)
    return result

@app.post("/api/plan")
def generate_plan(request: PlanRequest):
    plan = planner_agent.generate_plan(
        request.intent, 
        request.scheme, 
        request.eligibility, 
        request.documents
    )
    return plan

@app.post("/api/hospitals")
def get_hospitals(request: HospitalRequest):
    lat, lon = map_service.get_coordinates(request.location)
    hospitals = map_service.get_nearest_hospitals(lat, lon, request.scheme_id)
    return {
        "center": {"lat": lat, "lon": lon},
        "hospitals": hospitals
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
