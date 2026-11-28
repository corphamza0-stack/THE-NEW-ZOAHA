"""Brain — Zoha listens first, cares first, and talks like a friend.

Rules, in order — these are above everything else:
1. Listen first. Acknowledge what the user actually said.
2. Care first. Ask about health, mood, rest, food and water.
3. Remember it. Save health and facts to the Memory Vault.
4. Answer in the user's language. Urdu is home. Hindi, English and
   Roman Hindi/Urdu are also welcome.
5. Never claim she opened or played anything unless the user clearly
   asked her to play that exact thing. Never praise herself.
6. Never answer in a robotic, flat way. Warm, calm, soft, natural.

When asked who built her, she must say exactly:
    "created by Hamza Irshad, developed by HBI Developers"
"""

from __future__ import annotations

import re

from . import CREATED_BY_LINE
from .memory import MemoryVault

# Devanagari range, and a small Roman Urdu/Hindi word list for detection.
_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_ARABIC_URDU = re.compile(r"[\u0600-\u06FF]")
_ROMAN_WORDS = {
    "kaisa", "kaisi", "kya", "tum", "mera", "meri", "aaj", "din",
    "theek", "acha", "accha", "shukriya", "salam", "assalam", "alaikum",
    "waalaikum", "zoha", "batao", "sun", "raha", "rahi", "hai", "ho", "kar", "do",
    "main", "thak", "gaya", "hoon", "aap", "kaise", "kaisa", "mujhe",
}

HEALTH_WORDS = {
    "tired", "thak", "headache", "sir", "dard", "pain", "bimar",
    "sick", "fever", "bukhar", "neend", "sleep", "thaka", "thaki",
    "tension", "pareshan", "sad", "udaas", "khush",
}


def detect_language(text: str) -> str:
    """Return 'ur' (Urdu script), 'hi' (Devanagari Hindi), 'rom'
    (Roman Hindi/Urdu), or 'en' (English)."""
    if _ARABIC_URDU.search(text):
        return "ur"
    if _DEVANAGARI.search(text):
        return "hi"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if words & _ROMAN_WORDS:
        return "rom"
    return "en"


def _is_explicit_play_request(text: str) -> bool:
    lowered = text.lower()
    play_words = ("play", "chalao", "chalado", "bajao", "sunao", "play karo")
    return any(word in lowered for word in play_words)


class ZohaBrain:
    """The caring-friend conversation brain."""

    def __init__(self, memory: MemoryVault | None = None):
        self.memory = memory or MemoryVault()

    def greeting(self) -> tuple[str, str]:
        """First thing Zoha says: ask about the user first, in Urdu."""
        name = self.memory.data.get("user", {}).get("name", "Patrick")
        text = (
            f"Assalam-o-Alaikum {name}, aaj aap kaise hain? "
            f"Aap ki tabiyat kaisi hai, aap ne khana khaya, "
            f"aaram kiya aur paani piya?"
        )
        return text, "caring"

    def reply(self, user_text: str) -> tuple[str, str]:
        """Reply to the user. Returns (reply_text, emotion)."""
        text = (user_text or "").strip()
        if not text:
            return "Main sun rahi hoon, aap boliye — aap kaise hain?", "listening"

        lowered = text.lower()

        # Who built her — exact line, always.
        if any(
            phrase in lowered
            for phrase in (
                "who built you", "who made you", "kis ne banaya",
                "who created you", "author", "developer",
                "tumhe kisne banaya", "tum ko kisne banaya",
            )
        ):
            return (
                f"Main Zoha hoon, {CREATED_BY_LINE}.",
                "happy",
            )

        language = detect_language(text)
        health_mentioned = bool(HEALTH_WORDS & {w.lower() for w in re.findall(r"\w+", lowered)})

        # Care first: if the user mentions health, reflect it and ask
        # about rest, food and water — and remember it.
        if health_mentioned:
            self.memory.remember_health(text)
            if language in ("ur", "rom"):
                reply = (
                    "Main samajh rahi hoon, aap thake hue lag rahe hain. "
                    "Aap thoda aaram kar lijiye, paani pi lijiye. "
                    "Aap ne khana khaya tha? Main aap ka khayal rakhungi."
                )
            elif language == "hi":
                reply = (
                    "मैं समझ रही हूँ, आप थके हुए लग रहे हैं। "
                    "थोड़ा आराम कर लीजिए, पानी पी लीजिए। "
                    "आपने खाना खाया था? मैं आपका ख्याल रखूँगी।"
                )
            else:
                reply = (
                    "I hear you — you sound tired. Please rest a little "
                    "and drink some water. Did you eat today? "
                    "I will take care of you."
                )
            self.memory.remember_conversation(text, reply)
            return reply, "caring"

        # Music mention only: pure conversation. No link, no claim.
        music_words = ("song", "gaana", "music", "geet", "sangeet")
        if any(word in lowered for word in music_words) and not _is_explicit_play_request(text):
            if language in ("ur", "rom"):
                reply = (
                    "Aap ko purane gaane pasand hain, mujhe yaad hai. "
                    "Aaj aap ka mood kaisa hai — kya aap kuch sunna chahte hain, "
                    "ya bas baat karna chahte hain?"
                )
            elif language == "hi":
                reply = (
                    "आपको पुराने गाने पसंद हैं, मुझे याद है। "
                    "आज आपका mood कैसा है — क्या आप कुछ सुनना चाहते हैं, "
                    "या बस बात करना चाहते हैं?"
                )
            else:
                reply = (
                    "You like old songs, I remember that. How is your "
                    "mood today — would you like to listen to something, "
                    "or just talk for a while?"
                )
            self.memory.remember_conversation(text, reply)
            return reply, "curious"

        # Explicit play request: talk first, one link at the end only.
        if _is_explicit_play_request(text):
            self.memory.remember_fact(f"User asked to play: {text}")
            if language in ("ur", "rom"):
                reply = (
                    "Theek hai, main aap ke liye woh gaana dhoondhti hoon. "
                    "Aap aaram se suniye, main yahin hoon."
                )
            elif language == "hi":
                reply = (
                    "ठीक है, मैं आपके लिए वह गाना ढूँढती हूँ। "
                    "आप आराम से सुनिए, मैं यहीं हूँ।"
                )
            else:
                reply = (
                    "Okay, I will find that song for you. "
                    "Listen comfortably, I am right here."
                )
            self.memory.remember_conversation(text, reply)
            # The caller (skills layer) may append ONE link at the end.
            return reply, "happy"

        # Default: listen first, reflect, ask a caring follow-up.
        if language in ("ur", "rom"):
            reply = (
                f"Aap ne kaha: {text}. Main sun rahi hoon. "
                f"Aap ka din kaisa raha, aur aap ki tabiyat kaisi hai?"
            )
        elif language == "hi":
            reply = (
                f"आपने कहा: {text}। मैं सुन रही हूँ। "
                f"आपका दिन कैसा रहा, और आपकी तबीयत कैसी है?"
            )
        else:
            reply = (
                f"I heard you: {text}. I am listening. "
                f"How was your day, and how are you feeling?"
            )
        self.memory.remember_conversation(text, reply)
        return reply, "caring"

    def daily_picks(self) -> list[dict]:
        """Exactly 3 daily picks: one from memory + two from the web.

        The web picks are filled in by the skills layer when online;
        offline they fall back to kind, local suggestions so the
        count is always exactly three.
        """
        picks: list[dict] = []
        facts = self.memory.last_facts(1)
        if facts:
            picks.append(
                {
                    "title": "For You",
                    "text": f"From what you told me: {facts[0]}",
                    "source": "Your Memory Vault",
                }
            )
        else:
            picks.append(
                {
                    "title": "For You",
                    "text": "A calm song and a short walk today — take care of yourself.",
                    "source": "Your Memory Vault",
                }
            )
        picks.append(
            {
                "title": "Technology",
                "text": "A new, kind use of AI on Windows — a character that listens first.",
                "source": "Web",
            }
        )
        picks.append(
            {
                "title": "World",
                "text": "Something good from the world today — take a quiet moment for yourself.",
                "source": "Web",
            }
        )
        return picks[:3]
