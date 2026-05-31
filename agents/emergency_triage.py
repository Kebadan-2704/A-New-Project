"""
MedAssist AI — Emergency Triage Agent
Detects emergency situations and provides immediate first-aid guidance.
"""

import json
from config import EMERGENCY_KEYWORDS, EMERGENCY_PROTOCOLS_PATH


class EmergencyTriageAgent:
    """Scans every message for emergency indicators. Safety first."""

    def __init__(self):
        self.keywords = [kw.lower() for kw in EMERGENCY_KEYWORDS]
        self.protocols = self._load_protocols()

    def _load_protocols(self) -> list:
        try:
            with open(EMERGENCY_PROTOCOLS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def check_emergency(self, message: str) -> dict | None:
        """
        Scan a message for emergency indicators.
        Returns emergency data if detected, None otherwise.
        """
        message_lower = message.lower()
        for keyword in self.keywords:
            if keyword in message_lower:
                protocol = self._find_protocol(keyword)
                return {
                    "is_emergency": True,
                    "matched_keyword": keyword,
                    "protocol": protocol,
                }
        return None

    def _find_protocol(self, keyword: str) -> dict | None:
        """Find the most relevant emergency protocol for a keyword."""
        for protocol in self.protocols:
            protocol_keywords = [kw.lower() for kw in protocol.get("keywords", [])]
            if keyword in protocol_keywords:
                return protocol
            # Partial match
            for pk in protocol_keywords:
                if keyword in pk or pk in keyword:
                    return protocol
        # Default emergency response
        return {
            "condition": "Medical Emergency",
            "severity": "EMERGENCY",
            "first_aid": [
                "Call emergency services IMMEDIATELY: 112 (general) or 108 (ambulance) in India",
                "Stay with the person and keep them calm",
                "Do not move the person unless they are in immediate danger",
                "Monitor breathing and consciousness",
                "Be prepared to perform CPR if the person stops breathing",
            ],
            "do_not": [
                "Do NOT leave the person alone",
                "Do NOT give food or water unless they are fully conscious",
                "Do NOT delay calling for professional help",
            ],
        }

    def format_emergency_response(self, emergency_data: dict) -> str:
        """Format the emergency response for display."""
        protocol = emergency_data.get("protocol", {})
        condition = protocol.get("condition", "Medical Emergency")
        first_aid = protocol.get("first_aid", [])
        do_not = protocol.get("do_not", [])

        first_aid_text = "\n".join(f"**{i+1}.** {step}" for i, step in enumerate(first_aid))
        do_not_text = "\n".join(f"- ❌ {item}" for item in do_not)

        return (
            f"## 🚨 EMERGENCY DETECTED: {condition}\n\n"
            f"### 📞 Call Emergency Services NOW\n"
            f"- **India Emergency**: 112\n"
            f"- **Ambulance**: 108\n"
            f"- **Poison Control**: 1800-11-6117\n\n"
            f"---\n\n"
            f"### ✅ Immediate Actions:\n{first_aid_text}\n\n"
            f"---\n\n"
            f"### 🚫 What NOT To Do:\n{do_not_text}\n\n"
            f"---\n"
            f"*⏱️ Every second counts. Do NOT wait for online advice — call for help NOW.*"
        )
