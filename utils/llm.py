"""
MedAssist AI — LLM Utility
Centralized LLM client with retry logic and fallback models.
"""

import time
from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL, TEMPERATURE, MAX_OUTPUT_TOKENS

# Fallback model order — try each until one works
FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash-lite",
]

_client = None


def get_client() -> genai.Client | None:
    """Get or create the singleton Gemini client."""
    global _client
    if _client is None and GEMINI_API_KEY:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate(
    prompt: str,
    temperature: float = TEMPERATURE,
    max_tokens: int = MAX_OUTPUT_TOKENS,
    image=None,
    max_retries: int = 3,
) -> str | None:
    """
    Generate content with automatic retry and fallback models.
    Returns the response text or None on failure.
    """
    client = get_client()
    if not client:
        return None

    models_to_try = [GEMINI_MODEL] + [m for m in FALLBACK_MODELS if m != GEMINI_MODEL]

    for model_name in models_to_try:
        for attempt in range(max_retries):
            try:
                contents = [prompt, image] if image else prompt
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=genai.types.GenerateContentConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens,
                    ),
                )
                if response and response.text:
                    return response.text

            except Exception as e:
                error_str = str(e)
                # Rate limit or overloaded — wait and retry
                if "429" in error_str or "503" in error_str or "UNAVAILABLE" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    wait_time = (attempt + 1) * 3  # 3s, 6s, 9s
                    time.sleep(wait_time)
                    continue
                # Other error — try next model
                break

    return None
