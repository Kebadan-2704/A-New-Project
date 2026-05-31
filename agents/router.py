"""
MedAssist AI — Query Router
Classifies user queries and routes them to the appropriate agent.
"""

from utils.llm import generate
from utils.prompts import ROUTER_PROMPT


class QueryRouter:
    """Routes user queries to the appropriate agent using LLM classification."""

    VALID_CATEGORIES = [
        "EMERGENCY", "SYMPTOM_ANALYSIS", "DRUG_INTERACTION",
        "MEDICAL_QA", "GREETING",
    ]

    def classify(self, query: str) -> str:
        """Classify a user query into a category."""
        prompt = ROUTER_PROMPT.format(query=query)
        result = generate(prompt, temperature=0.0, max_tokens=20)

        if result:
            category = result.strip().upper().replace(" ", "_")
            if category in self.VALID_CATEGORIES:
                return category
            for valid in self.VALID_CATEGORIES:
                if valid in category or category in valid:
                    return valid

        return self._fallback_classify(query)

    def _fallback_classify(self, query: str) -> str:
        """Simple keyword-based classification as fallback."""
        q = query.lower()

        emergency = ["emergency", "dying", "heart attack", "can't breathe", "chest pain", "unconscious", "suicide", "seizure", "choking"]
        if any(w in q for w in emergency):
            return "EMERGENCY"

        symptom = ["symptom", "feeling", "i have", "i feel", "pain in", "hurts", "suffering", "ache", "fever", "cough", "headache", "vomiting", "nausea", "dizzy", "swelling", "rash", "itching", "bleeding", "tired", "fatigue", "weakness", "sneezing"]
        if any(w in q for w in symptom):
            return "SYMPTOM_ANALYSIS"

        drug = ["drug", "medication", "medicine", "interaction", "take together", "combine", "side effect", "mixing", "tablet", "capsule", "dose"]
        if any(w in q for w in drug):
            return "DRUG_INTERACTION"

        greeting = ["hello", "hi ", "hey", "good morning", "good evening", "thanks", "thank you", "bye", "how are you"]
        if any(w in q for w in greeting):
            return "GREETING"

        return "MEDICAL_QA"
