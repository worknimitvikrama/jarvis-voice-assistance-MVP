# J.A.R.V.I.S. — Voice Assistant MVP

> *"At your service, Sir."*  
> A local, Jarvis-inspired AI voice assistant powered by Python, OpenAI, and your microphone.

---

## 📁 Project Files

```
jarvis/
├── jarvis.py          ← Main assistant script
├── requirements.txt   ← Python dependencies
├── .env.example       ← API key template
├── .env               ← Your actual keys (create this — never commit it)
└── README.md          ← This guide
```

---

## ⚙️ Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.9 or higher |
| pip | Latest |
| OpenAI API Key | Required |
| Microphone | Required |
| Internet connection | Required (for STT + LLM) |

---

## 🚀 Setup Instructions (Step by Step)

### Step 1 — Clone / download the project

Place all files in a folder, e.g.:
```
~/jarvis/
```

---

### Step 2 — Install system-level audio dependencies

**macOS:**
```bash
brew install portaudio
```

**Ubuntu / Debian Linux:**
```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev python3-pyaudio espeak
```

**Windows:**
> PyAudio ships with a pre-built wheel for Windows.  
> No extra step needed — `pip install` handles it.

---

### Step 3 — Create a Python virtual environment

```bash
cd ~/jarvis
python3 -m venv venv
```

Activate it:

| OS | Command |
|---|---|
| macOS / Linux | `source venv/bin/activate` |
| Windows (CMD) | `venv\Scripts\activate.bat` |
| Windows (PowerShell) | `venv\Scripts\Activate.ps1` |

You should see `(venv)` in your terminal prompt.

---

### Step 4 — Install Python dependencies

```bash
pip install -r requirements.txt
```

> **PyAudio trouble on macOS?** Try:
> ```bash
> pip install --global-option='build_ext' \
>             --global-option='-I/usr/local/include' \
>             --global-option='-L/usr/local/lib' \
>             pyaudio
> ```
>
> **PyAudio trouble on Windows?** Try installing from a wheel:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

---

### Step 5 — Add your OpenAI API key

```bash
cp .env.example .env
```

Open `.env` in any text editor and replace the placeholder:

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Get your key at: https://platform.openai.com/api-keys

---

### Step 6 — Run Jarvis

```bash
python jarvis.py
```

You should hear:

> *"J.A.R.V.I.S. online. Awaiting your command, Sir. Say 'Hi Jarvis' to begin."*

---

## 🎙️ How to Use

| Action | What to say |
|---|---|
| Wake up Jarvis | `"Hi Jarvis"` |
| Ask anything | `"What is quantum computing?"` |
| Get time & date | `"What time is it?"` / `"What's today's date?"` |
| Open Google | `"Open Google"` |
| Open YouTube | `"Open YouTube"` |
| Shut down | `"Goodbye Jarvis"` |

### Example session:
```
You:    "Hi Jarvis"
Jarvis: "Yes, Sir?"
You:    "What is the speed of light?"
Jarvis: "The speed of light in a vacuum is approximately 299,792 kilometres
         per second, Sir. Quite fast, even by my standards."
```

---

## 🗺️ Architecture Overview

```
Microphone Input
      │
      ▼
SpeechRecognition (Google STT)
      │
      ▼
Wake Word Check ──── "hi jarvis" found? ──── No ──▶ Loop
      │
     Yes
      │
      ▼
Listen for Command
      │
      ▼
Built-in Command Router
  ├── time/date      → local handler
  ├── open google    → webbrowser
  ├── open youtube   → webbrowser
  ├── goodbye jarvis → sys.exit()
  └── everything else → OpenAI GPT-4o-mini
      │
      ▼
pyttsx3 Text-to-Speech
      │
      ▼
Audio Output (speakers)
```

---

## 🧠 Conversational Memory

Jarvis remembers the **last 3 exchanges** (user + assistant pairs) per session.  
Memory resets when you restart the script.

This is implemented via a rolling list passed into every OpenAI API call as conversation history, keeping context alive across questions.

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `No module named 'pyaudio'` | Re-run the PyAudio install steps for your OS above |
| `OPENAI_API_KEY not found` | Make sure `.env` exists and key is set |
| Jarvis doesn't hear you | Check mic permissions in OS settings |
| Speech recognition fails | Ensure internet connection is active |
| Voice sounds robotic / wrong | Adjust `rate`/`voice` in `configure_voice()` |
| `OSError: [Errno -9996]` | No default audio input device found — check mic is plugged in |

---

## 🔧 Configuration Tweaks

All tuneable settings are at the top of `jarvis.py`:

```python
MEMORY_LIMIT = 3         # How many exchanges Jarvis remembers
engine.setProperty("rate", 175)    # Speaking speed
engine.setProperty("volume", 0.95) # Volume (0–1)
recognizer.energy_threshold = 300  # Mic sensitivity (lower = more sensitive)
recognizer.pause_threshold = 0.8   # Silence gap to end phrase (seconds)
```

To swap the model (e.g. to GPT-4o for better reasoning):
```python
model="gpt-4o"  # in ask_jarvis()
```

---

## 🚀 Upgrade Path (Post-MVP)

### 🖥️ GUI Interface
- Use **Tkinter** or **PyQt6** for a desktop window
- Add an animated waveform or glowing arc reactor icon
- Show conversation transcript in a chat panel

### 🎤 Better Wake Word Detection
- Replace Google STT polling with **Porcupine** (Picovoice) for always-on, offline wake word
- Much lower latency, works without internet

### 🔊 Premium Voice (ElevenLabs)
Replace `pyttsx3` with ElevenLabs API for a much more natural, Jarvis-like voice:
```python
import elevenlabs
elevenlabs.generate(text=reply, voice="Adam", model="eleven_monolingual_v1")
```

### 🏠 Home Automation
- Integrate **Home Assistant** REST API
- Control smart lights, thermostats, locks via voice

### 📅 Calendar & Productivity
- Connect **Google Calendar API** for schedule queries
- Integrate **Gmail API** to read/send emails

### 💻 System Control
- Control volume, brightness, screenshots via `pyautogui`
- Open/close applications with `subprocess`

### 🧠 Long-term Memory
- Store conversation history in **SQLite** or **ChromaDB** (vector DB)
- Jarvis can remember facts across sessions

### ☁️ Deploy as a Background Service
- Package with **PyInstaller** into a `.exe` / `.app`
- Run as a system tray app on startup

---

## 📜 License

MIT — use it, fork it, make it yours, Sir.
