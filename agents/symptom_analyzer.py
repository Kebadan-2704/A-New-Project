"""
MedAssist AI — Symptom Analyzer Agent
Multi-step symptom assessment with optional image analysis.
"""

from PIL import Image
from utils.llm import generate
from utils.prompts import SYMPTOM_ANALYZER_PROMPT, IMAGE_ANALYSIS_PROMPT
from utils.safety import get_safety_disclaimer
from rag.retriever import MedicalRetriever
from rag.evaluator import RelevanceEvaluator


class SymptomAnalyzerAgent:
    """Analyzes patient symptoms with optional image support."""

    def __init__(self):
        self.retriever = MedicalRetriever()
        self.evaluator = RelevanceEvaluator()

    def analyze_image(self, image: Image.Image) -> str:
        """Analyze a medical image using Gemini Vision."""
        result = generate(IMAGE_ANALYSIS_PROMPT, image=image)
        return result if result else "Image analysis is temporarily unavailable. Please describe the visual symptoms in text."

    def analyze(
        self,
        symptoms: str,
        duration: str = "Not specified",
        severity: str = "Not specified",
        location: str = "Not specified",
        notes: str = "None",
        image: Image.Image | None = None,
    ) -> dict:
        """Perform comprehensive symptom analysis."""
        # Image analysis
        image_analysis = ""
        if image:
            img_result = self.analyze_image(image)
            image_analysis = f"Visual Analysis from Uploaded Image:\n{img_result}"

        # RAG retrieval
        raw_docs = self.retriever.retrieve(symptoms)
        relevant_docs = self.evaluator.evaluate(raw_docs)
        context = self.evaluator.format_context(relevant_docs)
        citations = self.evaluator.get_citations(relevant_docs)

        # Generate analysis
        prompt = SYMPTOM_ANALYZER_PROMPT.format(
            context=context, symptoms=symptoms, duration=duration,
            severity=severity, location=location, notes=notes,
            image_analysis=image_analysis,
        )
        result = generate(prompt)

        if not result:
            return {
                "response": "Symptom analysis is temporarily unavailable due to high demand. Please try again in a few seconds.",
                "citations": [], "severity_level": "unknown",
            }

        # Extract severity from response
        severity_level = "moderate"
        lower = result.lower()
        if "emergency" in lower:
            severity_level = "emergency"
        elif "high" in lower and "severity" in lower:
            severity_level = "high"
        elif "low" in lower and "severity" in lower:
            severity_level = "low"

        result += "\n\n" + get_safety_disclaimer()
        return {"response": result, "citations": citations, "severity_level": severity_level}
