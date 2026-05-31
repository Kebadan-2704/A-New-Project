"""
MedAssist AI — Relevance Evaluator
Implements Corrective RAG by evaluating retrieved document relevance.
"""

from config import RELEVANCE_THRESHOLD


class RelevanceEvaluator:
    """Evaluates the relevance of retrieved documents using distance scores."""

    def __init__(self, threshold: float = RELEVANCE_THRESHOLD):
        self.threshold = threshold

    def evaluate(self, documents: list[dict]) -> list[dict]:
        """
        Filter documents based on relevance threshold.
        ChromaDB cosine distance: 0 = identical, 2 = opposite.
        Lower distance = more relevant.

        Returns only documents that pass the relevance threshold.
        """
        relevant = []
        for doc in documents:
            distance = doc.get("distance", 2.0)
            if distance <= self.threshold:
                doc["relevance_score"] = round(1 - (distance / 2), 3)  # Convert to 0-1 score
                relevant.append(doc)

        # Sort by relevance (lowest distance first)
        relevant.sort(key=lambda x: x.get("distance", 2.0))
        return relevant

    def format_context(self, documents: list[dict]) -> str:
        """Format relevant documents into a context string for the LLM."""
        if not documents:
            return "No relevant medical information found in the knowledge base."

        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc["metadata"].get("source", "Unknown Source")
            relevance = doc.get("relevance_score", 0)
            context_parts.append(
                f"--- Document {i} (Source: {source}, Relevance: {relevance:.0%}) ---\n"
                f"{doc['content']}\n"
            )

        return "\n".join(context_parts)

    def get_citations(self, documents: list[dict]) -> list[str]:
        """Extract unique source citations from documents."""
        citations = []
        seen = set()
        for doc in documents:
            source = doc["metadata"].get("source", "")
            title = doc["metadata"].get("title", "")
            citation = f"{title} — {source}" if title else source
            if citation and citation not in seen:
                citations.append(citation)
                seen.add(citation)
        return citations
