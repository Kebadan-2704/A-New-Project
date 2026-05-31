"""
MedAssist AI — Safety Guardrails
PII detection, content safety, and ethical guardrails.
"""

import re

# ─── PII Patterns ────────────────────────────────────────────────────
PII_PATTERNS = {
    "phone": r"\b(?:\+91[\-\s]?)?[6-9]\d{9}\b",
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "aadhaar": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    "pan": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "pincode": r"\b\d{6}\b",
}

# ─── Restricted Topics ──────────────────────────────────────────────
RESTRICTED_PHRASES = [
    "prescribe me",
    "give me a prescription",
    "what dosage should i take",
    "write me a prescription",
    "diagnose me",
    "give me a diagnosis",
    "am i going to die",
]


def redact_pii(text: str) -> str:
    """Remove personally identifiable information from text before sending to LLM."""
    redacted = text
    for pii_type, pattern in PII_PATTERNS.items():
        redacted = re.sub(pattern, f"[{pii_type.upper()}_REDACTED]", redacted)
    return redacted


def check_restricted_content(text: str) -> str | None:
    """Check if the user is asking for restricted medical actions.
    Returns a safety message if restricted, None otherwise.
    """
    text_lower = text.lower().strip()
    for phrase in RESTRICTED_PHRASES:
        if phrase in text_lower:
            return (
                "⚠️ **I cannot provide that type of medical advice.**\n\n"
                "MedAssist AI is designed for **informational purposes only**. I cannot:\n"
                "- Prescribe medications or dosages\n"
                "- Provide medical diagnoses\n"
                "- Replace professional medical consultation\n\n"
                "Please consult a qualified healthcare professional for personalized medical advice."
            )
    return None


def get_safety_disclaimer() -> str:
    """Return the standard medical disclaimer."""
    return (
        "---\n"
        "*⚕️ This information is for educational purposes only and does not constitute medical advice. "
        "Always consult a qualified healthcare professional for personal health concerns.*"
    )


def sanitize_input(text: str) -> str:
    """Clean and sanitize user input."""
    # Remove excessive whitespace
    text = " ".join(text.split())
    # Limit length to prevent prompt injection
    text = text[:2000]
    # Redact PII
    text = redact_pii(text)
    return text
