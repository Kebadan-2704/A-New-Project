"""
MedAssist AI — Drug Interaction Agent
Checks for interactions between medications.
"""

import json
from utils.llm import generate
from config import DRUG_INTERACTIONS_PATH
from utils.prompts import DRUG_INTERACTION_PROMPT
from utils.safety import get_safety_disclaimer
from rag.retriever import MedicalRetriever


class DrugInteractionAgent:
    """Checks drug interactions and provides safety information."""

    def __init__(self):
        self.retriever = MedicalRetriever()
        self.interactions_db = self._load_interactions()

    def _load_interactions(self) -> list:
        try:
            with open(DRUG_INTERACTIONS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _find_direct_interactions(self, drug_names: list[str]) -> list[dict]:
        """Search the local interaction database for direct matches."""
        found = []
        names_lower = [d.lower().strip() for d in drug_names]
        for interaction in self.interactions_db:
            d1 = interaction["drug1"].lower()
            d2 = interaction["drug2"].lower()
            for drug in names_lower:
                if drug in d1 or d1 in drug or drug in d2 or d2 in drug:
                    if interaction not in found:
                        found.append(interaction)
        return found

    def check_interactions(self, drug_names: list[str]) -> dict:
        """Check for interactions between given drugs."""
        if len(drug_names) < 1:
            return {"response": "Please provide at least one medication name.", "interactions_found": 0, "severity_levels": []}

        # Local DB search
        direct_matches = self._find_direct_interactions(drug_names)

        # Vector search
        vector_results = self.retriever.search_drug_interactions(drug_names)

        # Build context
        interaction_text = ""
        if direct_matches:
            for m in direct_matches:
                interaction_text += (
                    f"\nInteraction: {m['drug1']} + {m['drug2']}\n"
                    f"Severity: {m['severity']}\nDescription: {m['description']}\n"
                    f"Mechanism: {m['mechanism']}\nRecommendation: {m['recommendation']}\n---\n"
                )
        if vector_results:
            for r in vector_results[:5]:
                interaction_text += f"\n{r['content']}\n---\n"
        if not interaction_text:
            interaction_text = "No specific interaction data found for these medications."

        # Generate response
        drugs_str = ", ".join(drug_names)
        prompt = DRUG_INTERACTION_PROMPT.format(interactions=interaction_text, drugs=drugs_str)
        result = generate(prompt)

        if not result:
            return {
                "response": "Drug interaction check is temporarily unavailable. Please try again in a few seconds.",
                "interactions_found": len(direct_matches), "severity_levels": [],
            }

        result += "\n\n" + get_safety_disclaimer()
        severity_levels = list(set(m["severity"] for m in direct_matches))
        return {"response": result, "interactions_found": len(direct_matches), "severity_levels": severity_levels}
