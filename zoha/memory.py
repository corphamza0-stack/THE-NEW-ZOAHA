"""Memory Vault — Zoha's own built-in storage.

Zoha remembers the user in a small local JSON file. No account, no cloud
account, and no old Zoha data are needed. Everything is stored on the
user's own PC, in the user's home folder under ``.zoha-ai``.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path


def default_memory_dir() -> Path:
    return Path.home() / ".zoha-ai"


class MemoryVault:
    """Simple, human-readable memory storage for Zoha."""

    def __init__(self, memory_dir: str | Path | None = None):
        self.memory_dir = Path(memory_dir) if memory_dir else default_memory_dir()
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.memory_dir / "memory.json"
        self.data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {
                "user": {"name": "Patrick", "language": "ur"},
                "facts": [],
                "health": [],
                "conversations": [],
                "daily_picks": [],
            }
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                loaded = json.load(handle)
            if isinstance(loaded, dict):
                return loaded
        except (OSError, ValueError):
            pass
        return {
            "user": {"name": "Patrick", "language": "ur"},
            "facts": [],
            "health": [],
            "conversations": [],
            "daily_picks": [],
        }

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(self.data, handle, ensure_ascii=False, indent=2)

    def remember_fact(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        self.data.setdefault("facts", []).append(
            {"text": text, "at": datetime.now().isoformat()}
        )
        self.save()

    def remember_health(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        self.data.setdefault("health", []).append(
            {"text": text, "at": datetime.now().isoformat()}
        )
        self.save()

    def remember_conversation(self, user_text: str, zoha_text: str) -> None:
        self.data.setdefault("conversations", []).append(
            {
                "user": user_text,
                "zoha": zoha_text,
                "at": datetime.now().isoformat(),
            }
        )
        # Keep the file small and readable: last 200 turns only.
        self.data["conversations"] = self.data["conversations"][-200:]
        self.save()

    def last_health(self) -> str | None:
        health = self.data.get("health") or []
        if not health:
            return None
        return health[-1].get("text")

    def last_facts(self, count: int = 5) -> list[str]:
        facts = self.data.get("facts") or []
        return [item.get("text", "") for item in facts[-count:] if item.get("text")]

    def set_user_name(self, name: str) -> None:
        self.data.setdefault("user", {})["name"] = name.strip() or "Patrick"
        self.save()

    def set_language(self, language: str) -> None:
        # ur = Urdu, hi = Hindi, en = English, rom = Roman Hindi/Urdu
        self.data.setdefault("user", {})["language"] = language
        self.save()
