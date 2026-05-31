"""
MedAssist AI — Configuration
All global settings and constants.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─── API Configuration ──────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"

# ─── ChromaDB Configuration ─────────────────────────────────────────
CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(__file__), "data", "chroma_db")
COLLECTION_NAME = "medical_knowledge"

# ─── RAG Settings ────────────────────────────────────────────────────
RETRIEVAL_TOP_K = 5
RELEVANCE_THRESHOLD = 1.2  # ChromaDB cosine distance; lower = more similar

# ─── LLM Settings ────────────────────────────────────────────────────
TEMPERATURE = 0.0       # Zero temperature for medical safety
MAX_OUTPUT_TOKENS = 2048

# ─── Data Paths ──────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MEDICAL_KNOWLEDGE_PATH = os.path.join(DATA_DIR, "medical_knowledge.json")
DRUG_INTERACTIONS_PATH = os.path.join(DATA_DIR, "drug_interactions.json")
EMERGENCY_PROTOCOLS_PATH = os.path.join(DATA_DIR, "emergency_protocols.json")

# ─── App Info ────────────────────────────────────────────────────────
APP_NAME = "MedAssist AI"
APP_VERSION = "1.0.0"
APP_TAGLINE = "Your Intelligent Medical Knowledge Assistant"

# ─── Emergency Keywords (for fast triage detection) ──────────────────
EMERGENCY_KEYWORDS = [
    "heart attack", "cardiac arrest", "chest pain", "can't breathe",
    "cannot breathe", "difficulty breathing", "choking", "seizure",
    "stroke", "unconscious", "unresponsive", "severe bleeding",
    "heavy bleeding", "anaphylaxis", "allergic shock", "overdose",
    "poisoning", "suicidal", "suicide", "self harm", "drowning",
    "severe burn", "not breathing", "stopped breathing", "collapse",
    "convulsion", "paralysis", "sudden numbness", "blood in vomit",
    "coughing blood", "head injury", "skull fracture", "electric shock",
    "snake bite", "scorpion sting", "severe accident", "loss of consciousness",
]

# ─── Severity Levels ─────────────────────────────────────────────────
SEVERITY_COLORS = {
    "low": "#22C55E",       # Green
    "moderate": "#F59E0B",  # Amber
    "high": "#F97316",      # Orange
    "emergency": "#EF4444", # Red
}

SEVERITY_EMOJIS = {
    "low": "🟢",
    "moderate": "🟡",
    "high": "🟠",
    "emergency": "🔴",
}
