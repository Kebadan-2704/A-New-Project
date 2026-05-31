import os
import sys
import logging
import base64
from io import BytesIO
from PIL import Image
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

sys.path.insert(0, os.path.dirname(__file__))

from utils.safety import sanitize_input, check_restricted_content
from agents.emergency_triage import EmergencyTriageAgent
from agents.router import QueryRouter
from agents.medical_qa import MedicalQAAgent
from agents.symptom_analyzer import SymptomAnalyzerAgent
from agents.drug_interaction import DrugInteractionAgent
from rag.ingestion import ingest_all_data, is_db_populated

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MedAssistAPI")

app = FastAPI(title="MedAssist AI API", version="1.0.0")

# Enable CORS for React frontend (Vite runs on 5173 usually)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Agent instances
agents = {}

@app.on_event("startup")
async def startup_event():
    logger.info("Initializing medical knowledge base...")
    if not is_db_populated():
        ingest_all_data()
        
    logger.info("Loading AI Agents...")
    agents["triage"] = EmergencyTriageAgent()
    agents["router"] = QueryRouter()
    agents["qa"] = MedicalQAAgent()
    agents["symptom"] = SymptomAnalyzerAgent()
    agents["drug"] = DrugInteractionAgent()
    logger.info("Brain Online. MedAssist API is ready.")

# --- Models ---
class ChatRequest(BaseModel):
    query: str

class DrugRequest(BaseModel):
    drugs: List[str]

# --- Endpoints ---

@app.get("/")
def health_check():
    doc_count = agents["qa"].retriever.get_collection_count() if "qa" in agents else 0
    return {"status": "ok", "app": "MedAssist AI API", "documents": doc_count}

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    user_input = request.query
    sanitized = sanitize_input(user_input)

    # Safety Check
    restricted = check_restricted_content(sanitized)
    if restricted:
        return {"response": restricted, "agent": "safety", "severity": "unknown"}

    # Triage Check
    emergency = agents["triage"].check_emergency(sanitized)
    if emergency:
        response_text = agents["triage"].format_emergency_response(emergency)
        return {
            "response": response_text,
            "agent": "triage",
            "is_emergency": True,
            "severity": "emergency"
        }

    # Route Request
    category = agents["router"].classify(sanitized)
    logger.info(f"Routed to: {category}")

    if category == "EMERGENCY":
        emergency_data = {"is_emergency": True, "protocol": agents["triage"]._find_protocol(sanitized.lower())}
        response_text = agents["triage"].format_emergency_response(emergency_data)
        return {"response": response_text, "agent": "triage", "is_emergency": True, "severity": "emergency"}
        
    elif category == "GREETING":
        result = agents["qa"].greet(sanitized)
        return {"response": result["response"], "agent": "greeting", "severity": "low"}
        
    elif category == "SYMPTOM_ANALYSIS":
        result = agents["symptom"].analyze(symptoms=sanitized)
        return {
            "response": result["response"], 
            "agent": "symptom",
            "citations": result.get("citations", []),
            "severity": result.get("severity_level", "moderate")
        }
        
    elif category == "DRUG_INTERACTION":
        result = agents["drug"].check_interactions([sanitized])
        severity = "moderate" if result.get("interactions_found", 0) > 0 else "low"
        return {"response": result["response"], "agent": "drug", "severity": severity}
        
    else: # MEDICAL_QA
        result = agents["qa"].answer(sanitized)
        return {
            "response": result["response"], 
            "agent": "qa",
            "citations": result.get("citations", []),
            "severity": "low"
        }

@app.post("/api/drugs")
async def check_drugs_endpoint(request: DrugRequest):
    if not request.drugs:
        raise HTTPException(status_code=400, detail="No drugs provided")
        
    result = agents["drug"].check_interactions(request.drugs)
    
    severity = "low"
    if "CONTRAINDICATED" in result.get("severity_levels", []):
        severity = "emergency"
    elif "MAJOR" in result.get("severity_levels", []):
        severity = "high"
    elif "MODERATE" in result.get("severity_levels", []):
        severity = "moderate"
        
    return {
        "response": result["response"],
        "agent": "drug",
        "severity": severity,
        "interactions_found": result.get("interactions_found", 0)
    }

@app.post("/api/symptoms")
async def analyze_symptoms_endpoint(
    symptoms: str = Form(...),
    duration: str = Form(...),
    severity_level: str = Form(...),
    location: Optional[str] = Form("Not specified"),
    notes: Optional[str] = Form("None"),
    image: Optional[UploadFile] = File(None)
):
    sanitized = sanitize_input(symptoms)
    
    pil_image = None
    if image:
        contents = await image.read()
        try:
            pil_image = Image.open(BytesIO(contents))
        except Exception as e:
            logger.error(f"Image parsing failed: {e}")
            
    result = agents["symptom"].analyze(
        symptoms=sanitized,
        duration=duration,
        severity=severity_level,
        location=location,
        notes=notes,
        image=pil_image
    )
    
    return {
        "response": result["response"],
        "agent": "symptom",
        "citations": result.get("citations", []),
        "severity": result.get("severity_level", "moderate")
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
