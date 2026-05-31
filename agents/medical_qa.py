"""
MedAssist AI — Medical Q&A Agent
Core RAG agent for answering medical knowledge questions.
"""

from utils.llm import generate
from utils.prompts import MEDICAL_QA_PROMPT, GREETING_PROMPT
from utils.safety import get_safety_disclaimer
from rag.retriever import MedicalRetriever
from rag.evaluator import RelevanceEvaluator

FALLBACK_MSG = (
    "I'm currently experiencing high demand. Please try again in a few seconds. "
    "If the issue persists, try asking a simpler or more specific question."
)


class MedicalQAAgent:
    """Answers medical questions using RAG with citation."""

    def __init__(self):
        self.retriever = MedicalRetriever()
        self.evaluator = RelevanceEvaluator()

    def answer(self, query: str) -> dict:
        """Answer a medical question using RAG."""
        # 1. Retrieve
        raw_docs = self.retriever.retrieve(query, doc_type="medical_knowledge")
        relevant_docs = self.evaluator.evaluate(raw_docs)
        context = self.evaluator.format_context(relevant_docs)
        citations = self.evaluator.get_citations(relevant_docs)

        # 2. Generate with retry
        prompt = MEDICAL_QA_PROMPT.format(context=context, query=query)
        result = generate(prompt)

        if result:
            result += "\n\n" + get_safety_disclaimer()
            return {"response": result, "citations": citations, "has_context": len(relevant_docs) > 0}
        else:
            return {"response": FALLBACK_MSG, "citations": [], "has_context": False}

    def greet(self, query: str) -> dict:
        """Handle greeting/casual messages."""
        prompt = GREETING_PROMPT.format(query=query)
        result = generate(prompt, temperature=0.7, max_tokens=256)

        if result:
            return {"response": result, "citations": [], "has_context": False}
        return {
            "response": "Hello! I'm **MedAssist AI**. I can help with:\n\n"
                        "- **Medical Knowledge** — Ask any health question\n"
                        "- **Symptom Analysis** — Describe symptoms for assessment\n"
                        "- **Drug Interactions** — Check medication safety\n"
                        "- **Emergency Guidance** — Get first-aid help\n\n"
                        "How can I assist you today?",
            "citations": [], "has_context": False,
        }
