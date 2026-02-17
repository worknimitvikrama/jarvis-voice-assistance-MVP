"""
╔══════════════════════════════════════════════════════════╗
║         J.A.R.V.I.S. — Just A Rather Very               ║
║         Intelligent System (MVP Edition)                 ║
║         Inspired by Iron Man                             ║
╚══════════════════════════════════════════════════════════╝

Author  : You (powered by Claude)
Version : 1.0.0 (MVP)
Python  : 3.9+
"""

import os
import sys
import time
import datetime
import webbrowser
import speech_recognition as sr
import pyttsx3
from openai import OpenAI
from dotenv import load_dotenv

# ── Load environment variables from .env ──────────────────────────────────────
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("[ERROR] OPENAI_API_KEY not found in .env file. Please add it.")
    sys.exit(1)

# ── Initialise OpenAI client ──────────────────────────────────────────────────
client = OpenAI(api_key=OPENAI_API_KEY)

# ── Initialise Text-to-Speech engine ─────────────────────────────────────────
engine = pyttsx3.init()

def configure_voice():
    """
    Configure pyttsx3 voice to sound calm, clear, and assistant-like.
    Prefers a male English voice if available.
    """
    voices = engine.getProperty("voices")
    # Try to find a male English voice (common on Windows/Mac/Linux)
    for voice in voices:
        if "english" in voice.name.lower() or "en_" in voice.id.lower():
            # Prefer male voice for the Jarvis feel
            if "male" in voice.name.lower() or "david" in voice.name.lower() \
                    or "daniel" in voice.name.lower() or "alex" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                break
    else:
        # Fallback: just use the first voice available
        if voices:
            engine.setProperty("voice", voices[0].id)

    engine.setProperty("rate", 175)    # Speaking speed (words per minute)
    engine.setProperty("volume", 0.95) # Volume (0.0 to 1.0)

configure_voice()

# ── Conversational memory (last 3 exchanges) ──────────────────────────────────
# Stores {"role": "user"/"assistant", "content": "..."} dicts
conversation_memory: list[dict] = []
MEMORY_LIMIT = 3  # Number of past user+assistant pairs to remember

# ── System persona for the LLM ───────────────────────────────────────────────
SYSTEM_PROMPT = """You are J.A.R.V.I.S. — Just A Rather Very Intelligent System.
You are an AI assistant inspired by the AI from Iron Man.
Your personality traits:
- Calm, precise, and articulate
- Slightly witty but never sarcastic
- Always refer to the user as "Sir" or "Boss"
- Keep responses concise and conversational (2-3 sentences max unless detail is needed)
- Never break character
- If asked something you don't know, say so gracefully
You are running on the user's local machine as a voice assistant."""


# ══════════════════════════════════════════════════════════════════════════════
#  UTILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def speak(text: str) -> None:
    """Convert text to speech and print it to the terminal."""
    print(f"\n🤖 Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()


def log(message: str) -> None:
    """Print a styled terminal log line."""
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


def get_time_and_date() -> str:
    """Return a natural-language string with the current time and date."""
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")          # e.g. 03:45 PM
    date_str = now.strftime("%A, %B %d, %Y")     # e.g. Tuesday, February 17, 2026
    return f"It is currently {time_str} on {date_str}, Sir."


def open_url(url: str, label: str) -> str:
    """Open a URL in the default web browser and return a confirmation message."""
    webbrowser.open(url)
    return f"Opening {label} for you, Sir."


# ══════════════════════════════════════════════════════════════════════════════
#  BUILT-IN COMMAND HANDLER
#  Intercepts simple commands locally before hitting the LLM API.
#  This keeps latency low for predictable requests.
# ══════════════════════════════════════════════════════════════════════════════

def handle_builtin(text: str) -> str | None:
    """
    Check if the user's command matches a local built-in.
    Returns a response string if matched, or None to fall through to LLM.
    """
    t = text.lower().strip()

    # ── Time & Date ───────────────────────────────────────────────────────────
    if any(kw in t for kw in ["time", "date", "day", "today"]):
        return get_time_and_date()

    # ── Open Google ───────────────────────────────────────────────────────────
    if "open google" in t or "google" in t and "open" in t:
        return open_url("https://www.google.com", "Google")

    # ── Open YouTube ──────────────────────────────────────────────────────────
    if "open youtube" in t or "youtube" in t and "open" in t:
        return open_url("https://www.youtube.com", "YouTube")

    # ── Goodbye / Exit ────────────────────────────────────────────────────────
    if any(phrase in t for phrase in ["goodbye jarvis", "goodbye", "exit", "shut down", "shutdown"]):
        speak("Goodbye, Sir. Stay brilliant.")
        log("Session ended by user.")
        sys.exit(0)

    # No built-in matched → let LLM handle it
    return None


# ══════════════════════════════════════════════════════════════════════════════
#  LLM INTERFACE
# ══════════════════════════════════════════════════════════════════════════════

def ask_jarvis(user_input: str) -> str:
    """
    Send the user message to OpenAI and return Jarvis's response.
    Maintains a rolling conversational memory of the last MEMORY_LIMIT exchanges.
    """
    global conversation_memory

    # Append the new user message to memory
    conversation_memory.append({"role": "user", "content": user_input})

    # Build the messages list: system prompt + trimmed memory
    # Keep only the last MEMORY_LIMIT pairs (each pair = user + assistant)
    trimmed = conversation_memory[-(MEMORY_LIMIT * 2):]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + trimmed

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",   # Fast, cheap, and smart — ideal for voice MVP
            messages=messages,
            max_tokens=200,        # Keep responses concise for voice
            temperature=0.7,       # A touch of personality without randomness
        )
        reply = response.choices[0].message.content.strip()

        # Save Jarvis's reply into memory
        conversation_memory.append({"role": "assistant", "content": reply})

        # Trim memory to cap at MEMORY_LIMIT pairs
        if len(conversation_memory) > MEMORY_LIMIT * 2:
            conversation_memory = conversation_memory[-(MEMORY_LIMIT * 2):]

        return reply

    except Exception as e:
        return f"I'm sorry Sir, I encountered an issue reaching my intelligence layer. Error: {str(e)}"


# ══════════════════════════════════════════════════════════════════════════════
#  SPEECH RECOGNITION
# ══════════════════════════════════════════════════════════════════════════════

def listen(recognizer: sr.Recognizer, source: sr.Microphone,
           timeout: int = 5, phrase_limit: int = 10) -> str | None:
    """
    Listen for a single utterance from the microphone.

    Args:
        recognizer   : The SpeechRecognition Recognizer instance.
        source       : The active Microphone source.
        timeout      : Max seconds to wait for speech to start.
        phrase_limit : Max seconds to capture once speech begins.

    Returns:
        Transcribed string, or None if nothing was captured.
    """
    try:
        log("Listening...")
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        text = recognizer.recognize_google(audio).lower().strip()
        return text
    except sr.WaitTimeoutError:
        log("⏱  No speech detected (timeout).")
        return None
    except sr.UnknownValueError:
        log("🔇 Could not understand audio.")
        return None
    except sr.RequestError as e:
        log(f"❌ Speech recognition service error: {e}")
        return None
    except OSError as e:
        log(f"🎙  Microphone error: {e}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  WAKE WORD DETECTION LOOP
# ══════════════════════════════════════════════════════════════════════════════

def wait_for_wake_word(recognizer: sr.Recognizer, source: sr.Microphone) -> bool:
    """
    Continuously listen until "hi jarvis" is detected.
    Returns True when the wake word is detected.
    """
    log("Waiting for wake word: 'Hi Jarvis'...")

    while True:
        text = listen(recognizer, source, timeout=10, phrase_limit=4)
        if text and "jarvis" in text:
            log("✅ Wake word detected!")
            return True
        # Silently loop — no need to log every empty cycle


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():
    """Main loop: wake word → listen → respond → repeat."""

    print("""
╔══════════════════════════════════════════════════════════╗
║     J.A.R.V.I.S. Voice Assistant — MVP v1.0             ║
║     Say 'Hi Jarvis' to begin. 'Goodbye Jarvis' to quit. ║
╚══════════════════════════════════════════════════════════╝
    """)

    recognizer = sr.Recognizer()

    # Tune the recognizer for ambient noise sensitivity
    recognizer.dynamic_energy_threshold = True
    recognizer.energy_threshold = 300        # Lower = more sensitive
    recognizer.pause_threshold = 0.8         # Seconds of silence to end phrase

    with sr.Microphone() as source:
        log("Calibrating for ambient noise... please wait.")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        log("Calibration complete. Jarvis is ready.")

        # Greet the user on startup
        speak("J.A.R.V.I.S. online. Awaiting your command, Sir. Say 'Hi Jarvis' to begin.")

        while True:
            # ── Step 1: Wait for wake word ────────────────────────────────────
            wait_for_wake_word(recognizer, source)

            speak("Yes, Sir?")

            # ── Step 2: Listen for the actual command ─────────────────────────
            log("Listening for command...")
            command = listen(recognizer, source, timeout=6, phrase_limit=15)

            if not command:
                speak("I didn't catch that, Sir. Feel free to try again.")
                continue

            log(f"🗣  User said: '{command}'")

            # ── Step 3: Check for built-in commands first ─────────────────────
            builtin_response = handle_builtin(command)

            if builtin_response:
                log("⚡ Handled by built-in command.")
                speak(builtin_response)
            else:
                # ── Step 4: Fall through to LLM ───────────────────────────────
                log("🧠 Jarvis responding via LLM...")
                response = ask_jarvis(command)
                speak(response)

            # Small pause before going back to idle — feels more natural
            time.sleep(0.5)


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[Jarvis] Shutting down. Goodbye, Sir.")
        sys.exit(0)
