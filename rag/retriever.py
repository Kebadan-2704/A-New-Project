"""
MedAssist AI — Retriever
Handles querying ChromaDB for relevant medical documents.
"""

import chromadb
from config import CHROMA_PERSIST_DIR, COLLECTION_NAME, RETRIEVAL_TOP_K


class MedicalRetriever:
    """Retrieves relevant medical documents from ChromaDB."""

    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def retrieve(
        self,
        query: str,
        n_results: int = RETRIEVAL_TOP_K,
        doc_type: str | None = None,
    ) -> list[dict]:
        """
        Retrieve relevant documents for a query.

        Args:
            query: The search query
            n_results: Number of results to return
            doc_type: Filter by document type ('medical_knowledge', 'drug_interaction', 'emergency_protocol')

        Returns:
            List of dicts with keys: content, metadata, distance
        """
        where_filter = {"type": doc_type} if doc_type else None

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )
        except Exception as e:
            print(f"Retrieval error: {e}")
            return []

        documents = []
        if results and results["documents"] and results["documents"][0]:
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                documents.append({
                    "content": doc,
                    "metadata": meta,
                    "distance": dist,
                })

        return documents

    def search_drug_interactions(self, drug_names: list[str]) -> list[dict]:
        """Search for interactions between specific drugs."""
        results = []
        # Search for each drug name
        for drug in drug_names:
            docs = self.retrieve(drug, n_results=10, doc_type="drug_interaction")
            for doc in docs:
                if doc not in results:
                    results.append(doc)

        # Also search for drug pairs
        if len(drug_names) >= 2:
            pair_query = " and ".join(drug_names)
            pair_docs = self.retrieve(pair_query, n_results=5, doc_type="drug_interaction")
            for doc in pair_docs:
                if doc not in results:
                    results.append(doc)

        return results

    def search_emergency(self, query: str) -> list[dict]:
        """Search for emergency protocols."""
        return self.retrieve(query, n_results=3, doc_type="emergency_protocol")

    def get_collection_count(self) -> int:
        """Get the total number of documents in the collection."""
        return self.collection.count()
