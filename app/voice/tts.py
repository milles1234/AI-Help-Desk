"""Text-to-Speech (TTS) synthesis for PII-redacted responses."""

from openai import OpenAI

from app.config import get_settings


def synthesize_speech(redacted_text: str) -> bytes | None:
    """Convert already-redacted text to MP3 audio bytes, or None for browser/disabled TTS.

    IMPORTANT: Only pass PII-redacted output from `output_guard` to this function.
    """
    settings = get_settings()
    provider = settings.tts_provider.lower().strip()

    if provider in {"browser", "none", ""}:
        return None

    if provider == "openai":
        api_key = settings.openai_api_key or settings.llm_api_key
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for OpenAI TTS.")
        client = OpenAI(api_key=api_key)
        response = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=redacted_text,
        )
        return response.read()

    if provider == "elevenlabs":
        raise NotImplementedError("ElevenLabs TTS provider stub: configure ElevenLabs API call here.")

    raise ValueError(f"Unsupported TTS_PROVIDER: {settings.tts_provider}")
