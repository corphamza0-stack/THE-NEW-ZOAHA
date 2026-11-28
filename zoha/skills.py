"""Skills — the everyday things Zoha can do on the user's PC.

Rules:
- Open apps only when asked.
- Play music / YouTube ONLY on an explicit play request for a specific
  song or video. Talk first, then add ONE link at the very end.
  Never claim she opened or played anything on a mere mention.
- Never praise herself.
- Web search and file work are small, everyday jobs — not bulk work.
"""

from __future__ import annotations

import os
import platform
import subprocess
import webbrowser
from pathlib import Path

QUICK_LAUNCH = {
    "notepad": "notepad.exe" if platform.system() == "Windows" else "gedit",
    "calculator": "calc.exe" if platform.system() == "Windows" else "gnome-calculator",
    "browser": None,  # handled with webbrowser
    "youtube": "https://www.youtube.com",
    "music": "https://music.youtube.com",
}


def open_app(name: str) -> str:
    """Open a known app by name. Returns a plain status message."""
    key = name.strip().lower()
    if key == "browser":
        webbrowser.open("https://www.google.com")
        return "Browser opened."
    target = QUICK_LAUNCH.get(key)
    if not target:
        return f"I do not know how to open {name} yet."
    try:
        if platform.system() == "Windows":
            os.startfile(target)  # type: ignore[attr-defined]
        else:
            subprocess.Popen([target])
        return f"{name} opened."
    except Exception as exc:  # noqa: BLE001 - report plainly
        return f"I could not open {name}: {exc}"


def play_link(query: str) -> str:
    """Return ONE YouTube search link for an explicit play request.

    This function does NOT claim anything was played. The caller talks
    first, then may add this single link at the end.
    """
    from urllib.parse import quote_plus

    return f"https://www.youtube.com/results?search_query={quote_plus(query)}"


def web_search(query: str) -> str:
    """Open a web search in the browser and return a plain message."""
    from urllib.parse import quote_plus

    url = f"https://duckduckgo.com/?q={quote_plus(query)}"
    webbrowser.open(url)
    return "I searched the web for you."


def find_files(folder: str, pattern: str = "*") -> list[str]:
    """Find files matching a pattern under a folder (small, local)."""
    base = Path(folder).expanduser()
    if not base.exists():
        return []
    return [str(p) for p in base.rglob(pattern)][:20]


def create_file(path: str, text: str = "") -> str:
    """Create a text file, making parent folders if needed."""
    target = Path(path).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return f"Created {target}."


def list_skills() -> list[str]:
    return [
        "chat",
        "open_apps",
        "play_music_youtube_explicit_only",
        "web_search",
        "find_files",
        "create_files",
        "daily_picks",
        "remember_health",
        "tasks",
    ]
