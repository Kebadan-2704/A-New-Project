# 🏥 MedAssist AI — LLM Medical Chatbot

**A Multi-Agent RAG-based Medical Knowledge Assistant**

> Mini Project (MP2911) | Karunya Institute of Technology and Sciences
> Division of Data Science and Cyber Security | Semester VI

## 🌟 Features

| Agent | Description |
|:------|:------------|
| 📚 **Medical Q&A** | RAG-powered medical knowledge with source citations |
| 🔬 **Symptom Analyzer** | Multi-step symptom assessment with image upload support |
| 💊 **Drug Interaction** | Checks medication conflicts with severity classification |
| 🚨 **Emergency Triage** | Auto-detects emergencies and provides first-aid protocols |

### Novel Features
- **Corrective RAG Pipeline** — Self-verifying retrieval that checks relevance before answering
- **Multi-Modal Input** — Text + image analysis using Gemini Vision
- **Source Citations** — Every answer cites the exact medical source
- **PII Redaction** — Automatically removes personal health info before API calls
- **Safety Guardrails** — Temperature=0, disclaimers, emergency overrides

## 🚀 Quick Setup

### 1. Get a Free Gemini API Key
Visit [Google AI Studio](https://aistudio.google.com/) and create a free API key.

### 2. Configure API Key
Edit the `.env` file in the project root:
```
GEMINI_API_KEY=paste_your_key_here
```

### 3. Activate Virtual Environment
```bash
# Windows
.venv\Scripts\activate
```

### 4. Run the Application
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 🛠️ Tech Stack

| Layer | Technology |
|:------|:-----------|
| LLM | Google Gemini 2.0 Flash (free tier) |
| Vector DB | ChromaDB (local, persistent) |
| Embeddings | all-MiniLM-L6-v2 (via ChromaDB) |
| UI | Streamlit |
| Language | Python 3.11+ |

## 📁 Project Structure

```
Mini Project/
├── app.py                  # Main Streamlit application
├── config.py               # Configuration & constants
├── requirements.txt        # Python dependencies
├── .env                    # API keys (gitignored)
├── agents/                 # 4 Specialized AI Agents
│   ├── router.py           # Query classification
│   ├── medical_qa.py       # Medical Q&A (Core RAG)
│   ├── symptom_analyzer.py # Symptom analysis + image
│   ├── drug_interaction.py # Drug interaction checker
│   └── emergency_triage.py # Emergency detection
├── rag/                    # RAG Pipeline
│   ├── ingestion.py        # Data loading & embedding
│   ├── retriever.py        # ChromaDB retrieval
│   └── evaluator.py        # Corrective RAG scoring
├── utils/                  # Utilities
│   ├── prompts.py          # All LLM system prompts
│   ├── safety.py           # PII redaction & guardrails
│   └── styles.py           # Premium CSS theme
└── data/                   # Medical Knowledge Base
    ├── medical_knowledge.json
    ├── drug_interactions.json
    └── emergency_protocols.json
```

## ⚕️ Disclaimer

MedAssist AI is for **educational and informational purposes only**. It does NOT provide medical diagnoses or prescriptions. Always consult a qualified healthcare professional.
