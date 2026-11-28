# Zoha AI — New Version

Zoha is a brand-new, Stonic-inspired personal AI assistant. She is a
female character with a warm, calm, soft, natural female voice. She
listens first, then asks in Urdu about your health, mood, rest, food
and water, remembers it, and talks like a caring friend.

**Author:** Hamza Irshad
**Developer:** HBI Developers

When you ask Zoha who built her, she says exactly:

> created by Hamza Irshad, developed by HBI Developers

This is brand-new code. Nothing is reused from the old Zoha zip/code.

## What Zoha does

- **Listens first, cares first.** She reflects what you actually said,
  asks about your health, food, rest and mood, and remembers it in
  her Memory Vault (stored on your own PC).
- **Talks like a friend.** Urdu is her home language. She also speaks
  Hindi, English and Roman Hindi/Urdu, and always answers in the
  language you speak to her. The UI stays in clean, pure English.
- **Warm natural voice.** Microsoft natural voices first — Uzma for
  Urdu, Swara for Hindi, Aria for English — with emotion-based
  pitch and pace. Calm and soft, never robotic.
- **Everyday tasks.** Chat, open apps (Quick Launch), play music and
  YouTube, web search, manage tasks and skills, find and create
  files, and exactly **3 Daily Picks** every day (one from your
  memory, plus the best of the web).
- **Music rule.** Mentioning a song is only conversation — Zoha does
  not open or play anything, and does not praise herself. Only on a
  clear “play this exact song” request does she talk first and add
  **one** link at the very end.
- **Push-to-talk and mic.** The mic is always ready. There is a clear
  **Mute / Unmute** button. Mute stops Zoha listening.
- **Studio.** Voice, character, language, memory and background
  settings, plus a “Hear Zoha’s voice” test.

## Honest limits

Please read these before you judge the voice or the background mode:

1. **The microphone needs one tap to start.** Browsers and Windows
   cannot listen before a tap. Tap “Hold to Talk” once, then speak.
   This is a platform rule, not a bug.
2. **True system-tray background running is for the Windows desktop
   build.** Minimise the desktop app and Zoha keeps running. In a
   browser tab, closing the tab stops the web page — that is how
   browsers work.
3. **Microsoft neural voice streaming is not faked.** This app does
   not pretend to stream Microsoft’s neural TTS from a server.
   It picks the Microsoft natural voices already on your Windows
   PC first (Uzma / Swara / Aria in Windows 10/11 and Edge). If no
   natural voice is installed, Zoha falls back to the warmest voice
   on the device and says so plainly in Studio.

## How to upload to GitHub

The repo for this project is:

**corphamza0-stack/THE-NEW-ZOAHA**

Keep that exact name. Do not create a new repo for this package.

1. On GitHub, open `corphamza0-stack/THE-NEW-ZOAHA`.
2. Make sure the repo is **Private** (Settings → General → Danger Zone → Change visibility → Private) if you want it private.
3. On your PC, open a terminal in this folder and run:
   ```bash
   git init
   git add .
   git commit -m "Zoha AI v2 — brand-new build"
   git branch -M main
   git remote add origin https://github.com/corphamza0-stack/THE-NEW-ZOAHA.git
   git push -u origin main
   ```
   Or upload the files with the GitHub web “Add file → Upload files” button.
4. In Muse / GitHub settings, make sure the Muse GitHub App can
   access `THE-NEW-ZOAHA`, so future pushes work.

## How to run on Windows

You need Windows 10 or 11, Python 3.11, and a microphone.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy config.example.txt config.txt
python main.py
```

Zoha opens with a greeting in Urdu, asking how you are. Type or
tap “Hold to Talk”. Use **Mute** to stop her listening. Use
**Studio** for voice, language and memory settings. Use **Daily
Picks** for your 3 picks for today.

Your memory is stored locally at `%USERPROFILE%\.zoha-ai\memory.json`.

## How GitHub Actions builds the EXE

The workflow is `.github/workflows/build-exe.yml`.

On every push to `main` (or when you run it by hand from the
Actions tab), GitHub:

1. Checks out the code on `windows-latest`.
2. Sets up Python 3.11.
3. Installs `requirements.txt`.
4. Checks the Python files parse with `python -m py_compile`.
5. Builds a one-file Windows EXE with PyInstaller:
   `pyinstaller --onefile --windowed --name ZohaAI main.py`
6. Uploads `dist/ZohaAI.exe` as the build artifact
   **ZohaAI-Windows**.

Download the EXE from Actions → the latest run → Artifacts →
**ZohaAI-Windows**. Double-click `ZohaAI.exe` to run Zoha on any
Windows 10/11 PC — no Python needed on that PC.

## Files in this package

| File | What it does |
|---|---|
| `README.md` | This file — setup, GitHub, Windows, EXE, honest limits |
| `main.py` | The Windows desktop app (Tkinter UI, animated character, chat, Mute, Studio, Daily Picks, Quick Launch) |
| `requirements.txt` | Python packages: pyttsx3, SpeechRecognition, requests, PyInstaller |
| `config.example.txt` | Copy to `config.txt` — your name, language, voice mode |
| `.gitignore` | Keeps `config.txt`, memory, build output and EXEs out of Git |
| `zoha/__init__.py` | Version, author and developer credits |
| `zoha/brain.py` | Listen-first / care-first conversation, language detection, daily picks (exactly 3) |
| `zoha/memory.py` | Memory Vault — local JSON storage on your PC |
| `zoha/voice.py` | Microsoft natural voice selection (Uzma / Swara / Aria), emotion pitch/pace |
| `zoha/skills.py` | Open apps, explicit-only YouTube play link, web search, find/create files |
| `ui/index.html` | Clean pure-English web UI — animated character, chat, Mute, Studio, Daily Picks |
| `.github/workflows/build-exe.yml` | GitHub Actions: builds the Windows EXE on `windows-latest` |

## Credits

Created by Hamza Irshad, developed by HBI Developers.
