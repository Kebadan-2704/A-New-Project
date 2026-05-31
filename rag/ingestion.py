"""
MedAssist AI — Data Ingestion Pipeline
Loads medical data, processes it, and stores in ChromaDB.
"""

import json
import os
import chromadb

from config import (
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
    MEDICAL_KNOWLEDGE_PATH,
    DRUG_INTERACTIONS_PATH,
    EMERGENCY_PROTOCOLS_PATH,
)


def load_json(filepath: str) -> list:
    """Load a JSON file safely."""
    if not os.path.exists(filepath):
        print(f"[WARNING] File not found: {filepath}")
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def prepare_medical_documents(data: list) -> tuple[list, list, list]:
    """Convert medical knowledge entries into documents for ChromaDB."""
    documents, metadatas, ids = [], [], []
    for i, entry in enumerate(data):
        doc_text = f"Title: {entry['title']}\n\n{entry['content']}"
        documents.append(doc_text)
        metadatas.append({
            "source": entry.get("source", "Unknown"),
            "category": entry.get("category", "General"),
            "title": entry.get("title", ""),
            "type": "medical_knowledge",
        })
        ids.append(f"med_{i}")
    return documents, metadatas, ids


def prepare_drug_documents(data: list) -> tuple[list, list, list]:
    """Convert drug interaction entries into documents for ChromaDB."""
    documents, metadatas, ids = [], [], []
    for i, entry in enumerate(data):
        doc_text = (
            f"Drug Interaction: {entry['drug1']} and {entry['drug2']}\n"
            f"Severity: {entry['severity']}\n"
            f"Description: {entry['description']}\n"
            f"Mechanism: {entry['mechanism']}\n"
            f"Recommendation: {entry['recommendation']}"
        )
        documents.append(doc_text)
        metadatas.append({
            "drug1": entry["drug1"].lower(),
            "drug2": entry["drug2"].lower(),
            "severity": entry["severity"],
            "type": "drug_interaction",
        })
        ids.append(f"drug_{i}")
    return documents, metadatas, ids


def prepare_emergency_documents(data: list) -> tuple[list, list, list]:
    """Convert emergency protocols into documents for ChromaDB."""
    documents, metadatas, ids = [], [], []
    for i, entry in enumerate(data):
        first_aid_text = "\n".join(
            f"  {j+1}. {step}" for j, step in enumerate(entry["first_aid"])
        )
        do_not_text = "\n".join(f"  - {item}" for item in entry.get("do_not", []))
        doc_text = (
            f"Emergency: {entry['condition']}\n"
            f"Severity: {entry['severity']}\n\n"
            f"First Aid Steps:\n{first_aid_text}\n\n"
            f"What NOT To Do:\n{do_not_text}"
        )
        documents.append(doc_text)
        metadatas.append({
            "condition": entry["condition"],
            "severity": entry["severity"],
            "keywords": ", ".join(entry.get("keywords", [])),
            "type": "emergency_protocol",
        })
        ids.append(f"emg_{i}")
    return documents, metadatas, ids


def ingest_all_data() -> int:
    """Main ingestion function. Returns total documents ingested."""
    os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)

    # Delete existing collection if it exists (fresh start)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    total = 0

    # 1. Medical Knowledge
    med_data = load_json(MEDICAL_KNOWLEDGE_PATH)
    if med_data:
        docs, metas, ids = prepare_medical_documents(med_data)
        collection.add(documents=docs, metadatas=metas, ids=ids)
        total += len(docs)
        print(f"[OK] Ingested {len(docs)} medical knowledge documents")

    # 2. Drug Interactions
    drug_data = load_json(DRUG_INTERACTIONS_PATH)
    if drug_data:
        docs, metas, ids = prepare_drug_documents(drug_data)
        collection.add(documents=docs, metadatas=metas, ids=ids)
        total += len(docs)
        print(f"[OK] Ingested {len(docs)} drug interaction documents")

    # 3. Emergency Protocols
    emg_data = load_json(EMERGENCY_PROTOCOLS_PATH)
    if emg_data:
        docs, metas, ids = prepare_emergency_documents(emg_data)
        collection.add(documents=docs, metadatas=metas, ids=ids)
        total += len(docs)
        print(f"[OK] Ingested {len(docs)} emergency protocol documents")

    print(f"\n[DONE] Total documents ingested: {total}")
    return total


def is_db_populated() -> bool:
    """Check if ChromaDB already has data."""
    try:
        client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        collection = client.get_collection(COLLECTION_NAME)
        return collection.count() > 0
    except Exception:
        return False


if __name__ == "__main__":
    print("Starting MedAssist AI data ingestion...")
    ingest_all_data()
