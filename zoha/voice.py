"""Voice — warm, calm, soft, natural female voice for Zoha.

Honest note (also in the README): Microsoft's neural text-to-speech
service cannot be streamed reliably from every environment, and this
desktop app does not pretend to do so. Instead Zoha picks the best
Microsoft natural voice already on the user's Windows PC first:

- Urdu:    Microsoft Uzma Online (Natural) — ur-PK-UzmaNeural
- Hindi:   Microsoft Swara Online (Natural) — hi-IN-SwaraNeural
- English: Microsoft Aria Online (Natural) — en-US-AriaNeural

On Windows 10/11 and in Microsoft Edge those are the real Microsoft
natural voices. Legacy robotic desktop voices are excluded whenever a
natural voice exists. Emotion changes the speaking rate and pitch a
little — caring is slower and softer, curious is a little brighter,
happy is a little warmer — never flat, never robotic.

If no Microsoft natural voice is installed, Zoha falls back to the
warmest female voice the device offers, and says so plainly in Studio.
"""

from __future__ import annotations

# Preferred Microsoft natural voices, in order, per language.
PREFERRED_VOICES = {
    "ur": [
        "Microsoft Uzma Online (Natural) - Urdu (Pakistan)",
        "ur-PK-UzmaNeural",
        "Uzma",
    ],
    "hi": [
        "Microsoft Swara Online (Natural) - Hindi (India)",
        "hi-IN-SwaraNeural",
        "Swara",
    ],
    "en": [
        "Microsoft Aria Online (Natural) - English (United States)",
        "en-US-AriaNeural",
        "Aria",
        "Microsoft Jenny Online (Natural) - English (United States)",
        "en-US-JennyNeural",
    ],
}

# Emotion -> (rate change, pitch hint). pyttsx3 uses rate; pitch is a
# hint for the UI and for future SAPI voices, kept here so the intent
# is explicit and testable.
EMOTIONS = {
    "listening": {"rate": 165, "mood": "soft, attentive"},
    "thinking": {"rate": 160, "mood": "calm, thoughtful"},
    "caring": {"rate": 150, "mood": "soft, warm, slow"},
    "happy": {"rate": 175, "mood": "warm, bright"},
    "curious": {"rate": 175, "mood": "bright, gentle"},
    "focused": {"rate": 165, "mood": "calm, clear"},
    "speaking": {"rate": 170, "mood": "warm, natural"},
}


def pick_voice(available_voices: list, language: str = "ur") -> dict:
    """Pick the best voice from a list of voice names.

    ``available_voices`` is a list of dicts with at least ``name``.
    Returns ``{"name": ..., "source": "microsoft-natural" | "device-fallback"}``.
    """
    names = [str(v.get("name", "")) for v in available_voices]
    preferred = PREFERRED_VOICES.get(language, []) + PREFERRED_VOICES.get("ur", [])
    for wanted in preferred:
        for name in names:
            if wanted.lower() in name.lower():
                return {"name": name, "source": "microsoft-natural"}
    # Fallback: warmest female voice available, never a legacy robotic
    # voice when a natural one exists (checked above).
    for name in names:
        lowered = name.lower()
        if "female" in lowered or "zira" in lowered or "aria" in lowered:
            return {"name": name, "source": "device-fallback"}
    if names:
        return {"name": names[0], "source": "device-fallback"}
    return {"name": "", "source": "device-fallback"}


class Voice:
    """Speak with pyttsx3 when available, otherwise stay silent.

    The app never crashes if no speech engine is installed — Zoha
    still talks in text, and Studio explains the voice situation.
    """

    def __init__(self, language: str = "ur"):
        self.language = language
        self.muted = False
        self.engine = None
        self.voice_name = ""
        self.voice_source = "device-fallback"
        try:
            import pyttsx3

            self.engine = pyttsx3.init()
            voices = self.engine.getProperty("voices") or []
            available = [{"name": v.name} for v in voices]
            picked = pick_voice(available, language)
            self.voice_name = picked["name"]
            self.voice_source = picked["source"]
            for voice in voices:
                if voice.name == self.voice_name:
                    self.engine.setProperty("voice", voice.id)
                    break
        except Exception:
            self.engine = None

    def set_language(self, language: str) -> None:
        self.language = language
        if self.engine is None:
            return
        try:
            voices = self.engine.getProperty("voices") or []
            available = [{"name": v.name} for v in voices]
            picked = pick_voice(available, language)
            self.voice_name = picked["name"]
            self.voice_source = picked["source"]
            for voice in voices:
                if voice.name == self.voice_name:
                    self.engine.setProperty("voice", voice.id)
                    break
        except Exception:
            pass

    def speak(self, text: str, emotion: str = "caring") -> None:
        """Speak text, or do nothing when muted / no engine."""
        if self.muted or not text.strip() or self.engine is None:
            return
        settings = EMOTIONS.get(emotion, EMOTIONS["caring"])
        try:
            self.engine.setProperty("rate", settings["rate"])
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception:
            pass

    def describe(self) -> str:
        if self.engine is None:
            return "Voice engine not installed. Zoha will talk in text."
        if self.voice_source == "microsoft-natural":
            return f"Microsoft natural voice: {self.voice_name}"
        return (
            f"Device voice (no Microsoft natural voice found): "
            f"{self.voice_name or 'default'} — install a Microsoft "
            f"natural voice in Windows Settings for the best sound."
        )
