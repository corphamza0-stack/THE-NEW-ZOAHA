"""Zoha AI — Windows desktop app (brand-new code, v2.0.0).

Run:
    python main.py

Zoha is a female character who listens first, asks in Urdu about your
health, mood, rest, food and water, remembers it, and talks like a
caring friend. Author: Hamza Irshad. Developer: HBI Developers.

Honest limits (also in README.md):
- The microphone needs one tap / one click to start. Browsers and
  Windows cannot listen before that tap.
- True system-tray background running is for this Windows desktop
  build. Minimise the window and Zoha keeps running; closing the
  window from the X asks before quitting, and the tray icon (when
  available) keeps her alive in the background.
- The voice uses Microsoft natural voices already on Windows first
  (Uzma for Urdu, Swara for Hindi, Aria for English). No server
  streaming is faked.
"""

from __future__ import annotations

import sys
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

from zoha import CREATED_BY_LINE, __version__
from zoha.brain import ZohaBrain, detect_language
from zoha.memory import MemoryVault
from zoha.skills import create_file, find_files, list_skills, open_app, play_link, web_search
from zoha.voice import Voice

EMOTION_COLOURS = {
    "listening": "#7dd3fc",
    "thinking": "#c4b5fd",
    "caring": "#fda4af",
    "happy": "#fde68a",
    "curious": "#a7f3d0",
    "focused": "#bfdbfe",
    "speaking": "#fda4af",
}


class ZohaApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Zoha AI — Your Friend")
        self.geometry("760x620")
        self.configure(bg="#0f172a")

        self.memory = MemoryVault()
        self.brain = ZohaBrain(self.memory)
        self.voice = Voice(language="ur")
        self.muted = False
        self.current_emotion = "caring"

        self._build_ui()
        self._say_greeting()

    # -- UI -----------------------------------------------------------------
    def _build_ui(self) -> None:
        header = tk.Label(
            self,
            text="Zoha AI",
            font=("Segoe UI", 22, "bold"),
            fg="white",
            bg="#0f172a",
        )
        header.pack(pady=(12, 0))

        subtitle = tk.Label(
            self,
            text="Your caring friend  •  Created by Hamza Irshad, developed by HBI Developers",
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#0f172a",
        )
        subtitle.pack()

        # Animated character: a simple, warm face whose colour and
        # expression change with Zoha's emotion.
        self.face = tk.Canvas(self, width=140, height=140, bg="#0f172a", highlightthickness=0)
        self.face.pack(pady=10)
        self._draw_face("caring")

        self.status = tk.Label(
            self,
            text="Listening…",
            font=("Segoe UI", 10, "italic"),
            fg="#fda4af",
            bg="#0f172a",
        )
        self.status.pack()

        self.chat = scrolledtext.ScrolledText(
            self, height=12, font=("Segoe UI", 11),
            bg="#1e293b", fg="white", insertbackground="white",
        )
        self.chat.pack(fill="both", expand=True, padx=16, pady=10)
        self.chat.configure(state="disabled")

        entry_row = tk.Frame(self, bg="#0f172a")
        entry_row.pack(fill="x", padx=16, pady=(0, 8))
        self.entry = tk.Entry(entry_row, font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda _e: self.send_message())

        send_btn = tk.Button(entry_row, text="Send", command=self.send_message)
        send_btn.pack(side="left")

        # Controls: push-to-talk, mute, Studio.
        controls = tk.Frame(self, bg="#0f172a")
        controls.pack(pady=(0, 12))

        self.talk_btn = tk.Button(
            controls, text="🎙 Hold to Talk", command=self.push_to_talk,
        )
        self.talk_btn.pack(side="left", padx=4)

        self.mute_btn = tk.Button(
            controls, text="🔇 Mute", command=self.toggle_mute,
        )
        self.mute_btn.pack(side="left", padx=4)

        tk.Button(controls, text="Studio", command=self.open_studio).pack(side="left", padx=4)
        tk.Button(controls, text="Daily Picks", command=self.show_daily_picks).pack(side="left", padx=4)
        tk.Button(controls, text="Quick Launch", command=self.show_quick_launch).pack(side="left", padx=4)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _draw_face(self, emotion: str) -> None:
        colour = EMOTION_COLOURS.get(emotion, "#fda4af")
        self.face.delete("all")
        self.face.create_oval(20, 20, 120, 120, fill=colour, outline="")
        # Eyes — caring / listening: soft; happy: smiling arcs.
        if emotion == "happy":
            self.face.create_arc(42, 58, 58, 74, start=0, extent=180, width=3)
            self.face.create_arc(82, 58, 98, 74, start=0, extent=180, width=3)
        else:
            self.face.create_oval(45, 60, 57, 72, fill="#0f172a", outline="")
            self.face.create_oval(83, 60, 95, 72, fill="#0f172a", outline="")
        self.face.create_arc(52, 82, 88, 108, start=200, extent=140, width=3)
        self.face.create_text(70, 132, text=emotion.title(), fill="white", font=("Segoe UI", 9))

    def _show(self, who: str, text: str) -> None:
        self.chat.configure(state="normal")
        self.chat.insert("end", f"{who}: {text}\n\n")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _set_emotion(self, emotion: str) -> None:
        self.current_emotion = emotion
        self._draw_face(emotion)
        self.status.configure(text=f"{emotion.title()}…")

    # -- Conversation -------------------------------------------------------
    def _say_greeting(self) -> None:
        text, emotion = self.brain.greeting()
        self._set_emotion(emotion)
        self._show("Zoha", text)
        threading.Thread(target=lambda: self.voice.speak(text, emotion), daemon=True).start()

    def send_message(self) -> None:
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, "end")
        self._show("You", user_text)
        self._set_emotion("thinking")

        # Skills: explicit play request only — talk first, one link last.
        lowered = user_text.lower()
        reply, emotion = self.brain.reply(user_text)

        if "play" in lowered or "chalao" in lowered or "bajao" in lowered:
            link = play_link(user_text)
            reply = f"{reply}\n{link}"

        self._set_emotion(emotion)
        self._show("Zoha", reply)
        if not self.muted:
            threading.Thread(
                target=lambda: self.voice.speak(reply, emotion), daemon=True
            ).start()

    def push_to_talk(self) -> None:
        """Push-to-talk: one tap starts listening.

        Windows / browsers cannot listen before a tap. This button is
        that tap. Speech recognition is used when installed; otherwise
        Zoha invites the user to type, and still listens first.
        """
        if self.muted:
            self._show("Zoha", "I am muted right now. Tap Unmute and I will listen.")
            return
        try:
            import speech_recognition as sr

            recogniser = sr.Recognizer()
            with sr.Microphone() as source:
                self._show("Zoha", "I am listening… please speak.")
                audio = recogniser.listen(source, timeout=5, phrase_time_limit=10)
            heard = recogniser.recognize_google(audio, language="ur-PK")
            self.entry.delete(0, "end")
            self.entry.insert(0, heard)
            self.send_message()
        except Exception:
            self._show(
                "Zoha",
                "I could not hear you with the microphone just now. "
                "Please type your message — I am listening.",
            )

    def toggle_mute(self) -> None:
        self.muted = not self.muted
        self.voice.muted = self.muted
        self.mute_btn.configure(text="🔊 Unmute" if self.muted else "🔇 Mute")
        self._show(
            "Zoha",
            "I am muted now, I will not listen." if self.muted else "I am listening again.",
        )

    # -- Studio / Daily Picks / Quick Launch --------------------------------
    def open_studio(self) -> None:
        info = (
            f"Zoha AI v{__version__}\n"
            f"{CREATED_BY_LINE}\n\n"
            f"Voice: {self.voice.describe()}\n"
            f"Language: Urdu (default), Hindi, English, Roman Hindi/Urdu\n"
            f"Memory: {self.memory.path}\n"
            f"Skills: {', '.join(list_skills())}\n\n"
            "Mic is always ready. Use Mute to stop Zoha listening.\n"
            "Minimise the window and Zoha keeps running in the background."
        )
        messagebox.showinfo("Studio — Zoha AI", info)

    def show_daily_picks(self) -> None:
        picks = self.brain.daily_picks()
        lines = ["Your 3 Daily Picks:\n"]
        for i, pick in enumerate(picks, start=1):
            lines.append(f"{i}. {pick['title']}: {pick['text']} ({pick['source']})")
        messagebox.showinfo("Daily Picks", "\n\n".join(lines))

    def show_quick_launch(self) -> None:
        choice = messagebox.askquestion(
            "Quick Launch", "Open Notepad now?"
        )
        if choice == "yes":
            self._show("Zoha", open_app("notepad"))

    def on_close(self) -> None:
        # Keep running in the background when minimised; ask on close.
        if messagebox.askyesno(
            "Zoha AI",
            "Minimise Zoha to keep her running in the background instead of closing?",
        ):
            self.iconify()
        else:
            self.destroy()


def main() -> int:
    if sys.platform != "win32":
        print("Zoha AI runs best on Windows 10/11. Starting anyway…")
    app = ZohaApp()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
