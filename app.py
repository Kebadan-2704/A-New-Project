"""
MedAssist AI — Main Streamlit Application
Multi-Agent RAG Medical Chatbot with Emergency Detection
"""

import streamlit as st
from PIL import Image
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

from config import APP_NAME, APP_TAGLINE, SEVERITY_EMOJIS, GEMINI_API_KEY
from utils.styles import get_css
from utils.prompts import DISCLAIMER
from utils.safety import sanitize_input, check_restricted_content
from agents.emergency_triage import EmergencyTriageAgent
from agents.router import QueryRouter
from agents.medical_qa import MedicalQAAgent
from agents.symptom_analyzer import SymptomAnalyzerAgent
from agents.drug_interaction import DrugInteractionAgent
from rag.ingestion import ingest_all_data, is_db_populated

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MedAssist")

# ─── Page Config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title=f"{APP_NAME} — Medical Knowledge Assistant",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(get_css(), unsafe_allow_html=True)


# ─── Session State ───────────────────────────────────────────────────
def init_state():
    defaults = {
        "messages": [],
        "mode": "💬 Medical Chat",
        "db_ready": False,
        "query_count": 0,
        "emergency_count": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


# ─── Load Agents ─────────────────────────────────────────────────────
@st.cache_resource
def load_agents():
    logger.info("Loading agents...")
    return {
        "triage": EmergencyTriageAgent(),
        "router": QueryRouter(),
        "qa": MedicalQAAgent(),
        "symptom": SymptomAnalyzerAgent(),
        "drug": DrugInteractionAgent(),
    }


def ensure_db():
    if not st.session_state.db_ready:
        if not is_db_populated():
            with st.spinner("Initializing medical knowledge base..."):
                ingest_all_data()
        st.session_state.db_ready = True


# ─── Sidebar ─────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown(
            '<div style="text-align:center;padding:0.5rem 0 0.2rem">'
            '<span style="font-size:2.5rem">🏥</span><br>'
            '<span class="sidebar-title">MedAssist AI</span><br>'
            f'<span style="color:#94A3B8;font-size:0.8rem">{APP_TAGLINE}</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.divider()

        mode = st.radio(
            "**Select Mode**",
            ["💬 Medical Chat", "🔬 Symptom Analysis", "💊 Drug Interaction"],
            index=["💬 Medical Chat", "🔬 Symptom Analysis", "💊 Drug Interaction"].index(st.session_state.mode),
            key="mode_selector",
        )
        st.session_state.mode = mode

        st.divider()

        mode_info = {
            "💬 Medical Chat": "Ask any medical question. Get evidence-based answers with source citations from WHO, NIH, and clinical guidelines.",
            "🔬 Symptom Analysis": "Describe your symptoms and upload images for a preliminary AI assessment with severity rating.",
            "💊 Drug Interaction": "Check if your medications interact with each other. Get severity levels and recommendations.",
        }
        st.info(mode_info.get(mode, ""))

        st.divider()

        # Stats card
        try:
            agents = load_agents()
            doc_count = agents["qa"].retriever.get_collection_count()
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-value">{doc_count}</div>
                    <div class="stat-label">Medical Documents</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        except Exception:
            pass

        st.divider()

        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.session_state.query_count = 0
            st.session_state.emergency_count = 0
            st.rerun()

        if GEMINI_API_KEY:
            st.success("✅ API Key Connected")
        else:
            st.error("❌ API Key Missing")

        # Build info
        st.markdown(
            '<div style="text-align:center;padding:1rem 0 0;color:#64748B;font-size:0.7rem">'
            'Multi-Agent RAG Architecture<br>'
            'Gemini 2.5 Flash + ChromaDB<br>'
            'v1.0.0'
            '</div>',
            unsafe_allow_html=True,
        )


# ─── Header ──────────────────────────────────────────────────────────
def render_header():
    st.markdown(
        f"""
        <div class="app-header">
            <h1>🏥 {APP_NAME}</h1>
            <p>{APP_TAGLINE} — Powered by Multi-Agent RAG Architecture</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Metrics row
    agents = load_agents()
    doc_count = agents["qa"].retriever.get_collection_count()
    st.markdown(
        f"""
        <div class="metrics-row">
            <div class="metric-card">
                <div class="metric-icon">📚</div>
                <div class="metric-value">{doc_count}</div>
                <div class="metric-label">Documents</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">🤖</div>
                <div class="metric-value">4</div>
                <div class="metric-label">AI Agents</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">💬</div>
                <div class="metric-value">{st.session_state.query_count}</div>
                <div class="metric-label">Queries</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">🛡️</div>
                <div class="metric-value">{st.session_state.emergency_count}</div>
                <div class="metric-label">Emergencies</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── Agent Badge Helper ─────────────────────────────────────────────
AGENT_BADGES = {
    "qa": '<span class="agent-badge agent-qa">📚 Medical Q&A Agent</span>',
    "symptom": '<span class="agent-badge agent-symptom">🔬 Symptom Analyzer</span>',
    "drug": '<span class="agent-badge agent-drug">💊 Drug Interaction Agent</span>',
    "triage": '<span class="agent-badge agent-triage">🚨 Emergency Triage</span>',
    "greeting": '<span class="agent-badge agent-greeting">👋 Greeting</span>',
}


# ─── Chat History ────────────────────────────────────────────────────
def render_chat_history():
    for msg in st.session_state.messages:
        role = msg["role"]
        with st.chat_message(role, avatar="🧑‍💻" if role == "user" else "🏥"):
            # Emergency banner
            if msg.get("is_emergency"):
                st.markdown(
                    '<div class="emergency-banner"><h3>🚨 EMERGENCY DETECTED</h3>'
                    '<p>Call 112 (India) or your local emergency number immediately</p></div>',
                    unsafe_allow_html=True,
                )

            # Agent badge
            agent = msg.get("agent")
            if agent and role == "assistant":
                st.markdown(AGENT_BADGES.get(agent, ""), unsafe_allow_html=True)

            st.markdown(msg["content"])

            # Severity badge
            severity = msg.get("severity")
            if severity and severity != "unknown":
                emoji = SEVERITY_EMOJIS.get(severity, "")
                st.markdown(
                    f'<span class="severity-badge severity-{severity}">'
                    f'{emoji} {severity.upper()} SEVERITY</span>',
                    unsafe_allow_html=True,
                )

            # Citations
            citations = msg.get("citations", [])
            if citations:
                with st.expander("📄 Sources & Citations"):
                    for c in citations:
                        st.markdown(f"- {c}")


# ─── Process Chat — FIXED ROUTING ────────────────────────────────────
def process_chat(user_input: str):
    agents = load_agents()
    sanitized = sanitize_input(user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})
    st.session_state.query_count += 1

    # Safety check
    restricted = check_restricted_content(sanitized)
    if restricted:
        st.session_state.messages.append({"role": "assistant", "content": restricted})
        return

    # Emergency check (ALWAYS runs first)
    emergency = agents["triage"].check_emergency(sanitized)
    if emergency:
        response_text = agents["triage"].format_emergency_response(emergency)
        st.session_state.messages.append({
            "role": "assistant", "content": response_text,
            "is_emergency": True, "agent": "triage",
        })
        st.session_state.emergency_count += 1
        logger.info("Emergency detected for query: %s", sanitized[:50])
        return

    # Route to the CORRECT agent
    category = agents["router"].classify(sanitized)
    logger.info("Router classified '%s' as %s", sanitized[:40], category)

    if category == "EMERGENCY":
        emergency_data = {"is_emergency": True, "protocol": agents["triage"]._find_protocol(sanitized.lower())}
        response_text = agents["triage"].format_emergency_response(emergency_data)
        st.session_state.messages.append({
            "role": "assistant", "content": response_text,
            "is_emergency": True, "agent": "triage",
        })
        st.session_state.emergency_count += 1

    elif category == "GREETING":
        result = agents["qa"].greet(sanitized)
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"], "agent": "greeting",
        })

    elif category == "SYMPTOM_ANALYSIS":
        # ✅ FIXED: Route to Symptom Analyzer, not Medical QA
        result = agents["symptom"].analyze(symptoms=sanitized)
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"],
            "citations": result.get("citations", []),
            "severity": result.get("severity_level", "moderate"),
            "agent": "symptom",
        })

    elif category == "DRUG_INTERACTION":
        # ✅ FIXED: Route to Drug Interaction agent
        # Try to extract drug names from the query
        words = sanitized.split()
        # Pass the whole query — the agent will search
        result = agents["drug"].check_interactions([sanitized])
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"],
            "severity": "moderate" if result.get("interactions_found", 0) > 0 else "low",
            "agent": "drug",
        })

    else:  # MEDICAL_QA
        result = agents["qa"].answer(sanitized)
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"],
            "citations": result.get("citations", []),
            "agent": "qa",
        })


# ─── Symptom Analysis Form ──────────────────────────────────────────
def render_symptom_form():
    st.markdown("### 🔬 Symptom Analysis")
    st.markdown("Describe your symptoms below for a preliminary AI assessment.")

    with st.form("symptom_form", clear_on_submit=True):
        symptoms = st.text_area(
            "**Describe your symptoms**",
            placeholder="e.g., I've been having headaches, fatigue, and blurred vision for 3 days...",
            height=100,
        )
        col1, col2 = st.columns(2)
        with col1:
            duration = st.selectbox("**Duration**", [
                "Less than 24 hours", "1-3 days", "4-7 days",
                "1-2 weeks", "2-4 weeks", "More than a month",
            ])
            severity = st.slider("**Pain Severity (1-10)**", 1, 10, 5)
        with col2:
            location = st.text_input("**Body Location**", placeholder="e.g., Head, Chest, Abdomen")
            notes = st.text_input("**Additional Notes**", placeholder="e.g., Worse at night, after eating...")

        uploaded_image = st.file_uploader(
            "📷 **Upload Image** (optional — skin condition, rash, wound, etc.)",
            type=["jpg", "jpeg", "png"],
        )

        submitted = st.form_submit_button("🔬 Analyze Symptoms", use_container_width=True)

    if submitted and symptoms:
        agents = load_agents()
        image = None
        if uploaded_image:
            image = Image.open(uploaded_image)
            st.image(image, caption="Uploaded Image", width=300)

        with st.spinner("🔬 Analyzing symptoms with AI..."):
            result = agents["symptom"].analyze(
                symptoms=sanitize_input(symptoms),
                duration=duration, severity=str(severity),
                location=location or "Not specified",
                notes=notes or "None", image=image,
            )

        st.session_state.query_count += 1
        user_msg = f"**Symptom Analysis Request**\n- Symptoms: {symptoms}\n- Duration: {duration}\n- Severity: {severity}/10\n- Location: {location or 'Not specified'}"
        st.session_state.messages.append({"role": "user", "content": user_msg})
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"],
            "citations": result.get("citations", []),
            "severity": result.get("severity_level", "moderate"),
            "agent": "symptom",
        })
        st.rerun()


# ─── Drug Interaction Form ──────────────────────────────────────────
def render_drug_form():
    st.markdown("### 💊 Drug Interaction Checker")
    st.markdown("Enter your medications below to check for potential interactions.")

    with st.form("drug_form", clear_on_submit=True):
        st.markdown("**Enter medication names (one per line)**")
        drug1 = st.text_input("Medication 1", placeholder="e.g., Aspirin")
        drug2 = st.text_input("Medication 2", placeholder="e.g., Warfarin")
        drug3 = st.text_input("Medication 3 (optional)", placeholder="e.g., Omeprazole")

        submitted = st.form_submit_button("💊 Check Interactions", use_container_width=True)

    if submitted and drug1 and drug2:
        drugs = [d.strip() for d in [drug1, drug2, drug3] if d.strip()]
        agents = load_agents()

        with st.spinner("💊 Checking drug interactions..."):
            result = agents["drug"].check_interactions(drugs)

        severity = "low"
        if "CONTRAINDICATED" in result.get("severity_levels", []):
            severity = "emergency"
        elif "MAJOR" in result.get("severity_levels", []):
            severity = "high"
        elif "MODERATE" in result.get("severity_levels", []):
            severity = "moderate"

        st.session_state.query_count += 1
        user_msg = f"**Drug Interaction Check**\nMedications: {', '.join(drugs)}"
        st.session_state.messages.append({"role": "user", "content": user_msg})
        st.session_state.messages.append({
            "role": "assistant", "content": result["response"],
            "severity": severity, "agent": "drug",
        })
        st.rerun()


# ─── Footer ──────────────────────────────────────────────────────────
def render_footer():
    st.markdown(
        '<div class="app-footer">'
        'MedAssist AI v1.0 — Built with Streamlit, Gemini 2.5 Flash, ChromaDB<br>'
        'Multi-Agent RAG Architecture for Medical Knowledge Assistance<br>'
        '<em>For educational purposes only. Not a substitute for professional medical advice.</em>'
        '</div>',
        unsafe_allow_html=True,
    )


# ─── Main App ────────────────────────────────────────────────────────
def main():
    ensure_db()
    render_sidebar()
    render_header()

    # Disclaimer
    st.markdown(
        f'<div class="disclaimer-bar">'
        f'<strong>Medical Disclaimer:</strong> MedAssist AI is for <strong>informational and educational purposes only</strong>. '
        f'It does <strong>not</strong> provide medical diagnoses, treatment plans, or prescriptions. '
        f'Always consult a qualified healthcare professional for medical advice. '
        f'In case of emergency, call <strong>112</strong> (India) or your local emergency number immediately.'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Mode content
    mode = st.session_state.mode
    if mode == "🔬 Symptom Analysis":
        render_symptom_form()
    elif mode == "💊 Drug Interaction":
        render_drug_form()

    render_chat_history()

    if mode == "💬 Medical Chat":
        user_input = st.chat_input("Ask a medical question...")
        if user_input:
            with st.spinner("🧠 Thinking..."):
                process_chat(user_input)
            st.rerun()

    render_footer()


if __name__ == "__main__":
    main()
