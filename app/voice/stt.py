"""Speech-to-Text (STT) and spoken employee ID normalization."""

import io
import re

from openai import OpenAI

from app.config import get_settings

_SPOKEN_DIGITS = {
    "zero": "0",
    "oh": "0",
    "o": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
}

_SPOKEN_ID_PATTERN = re.compile(
    r"\b[eE]\s+(?:(?:zero|oh|o|one|two|three|four|five|six|seven|eight|nine|\d)\s*){2,4}\b",
    re.IGNORECASE,
)


def normalize_spoken_employee_id(transcript: str) -> tuple[str, bool]:
    """Normalize spoken employee IDs like 'E one oh two' into 'E102'.

    Returns (normalized_text, was_normalized).
    """
    was_normalized = False

    def _replace(match: re.Match[str]) -> str:
        nonlocal was_normalized
        tokens = match.group(0).strip().split()
        digits: list[str] = []
        for token in tokens[1:]:
            lower = token.lower()
            if lower in _SPOKEN_DIGITS:
                digits.append(_SPOKEN_DIGITS[lower])
            elif token.isdigit():
                digits.append(token)
        if not digits:
            return match.group(0)
        was_normalized = True
        return f"E{''.join(digits)}"

    normalized = _SPOKEN_ID_PATTERN.sub(_replace, transcript)
    return normalized, was_normalized


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> str:
    """Transcribe spoken audio bytes to text using configured STT provider."""
    settings = get_settings()
    provider = settings.stt_provider.lower().strip()

    if provider == "whisper":
        api_key = settings.openai_api_key or settings.llm_api_key
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for Whisper STT.")
        client = OpenAI(api_key=api_key)
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = filename
        result = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
        text, _ = normalize_spoken_employee_id(result.text)
        return text

    if provider == "deepgram":
        raise NotImplementedError("Deepgram STT provider stub: configure Deepgram SDK call here.")

    raise ValueError(f"Unsupported STT_PROVIDER: {settings.stt_provider}")
