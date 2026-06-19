# voice.py — Interruptible Voice Interaction
# Agent stops speaking the moment you start talking

import speech_recognition as sr
import asyncio
import edge_tts
import os
import pygame
import threading

# ── Best human-like voices ──
# Male voices:
#   en-US-GuyNeural        ← natural American male
#   en-US-ChristopherNeural ← deep professional male
#   en-IN-PrabhatNeural    ← Indian English male
# Female voices:
#   en-US-JennyNeural      ← natural American female
#   en-US-AriaNeural       ← warm friendly female
#   en-IN-NeerjaNeural     ← Indian English female

# ── Voice config ──
VOICE = "en-IN-NeerjaNeural"
SPEED = "+10%"

# ── Global flag: True = user interrupted, stop speaking ──
_interrupted = False
_listening_for_interrupt = False


def _interrupt_listener():
    """
    Runs in background while agent is speaking.
    The moment it hears ANY sound above threshold → sets _interrupted = True.
    """
    global _interrupted, _listening_for_interrupt
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 2000
    recognizer.dynamic_energy_threshold = False

    with sr.Microphone() as source:
        while _listening_for_interrupt:
            try:
                # Very short listen — just detect if user started speaking
                audio = recognizer.listen(source, timeout=0.5, phrase_time_limit=0.5)
                # If we got ANY audio → interrupt
                _interrupted = True
                _listening_for_interrupt = False
                break
            except sr.WaitTimeoutError:
                pass  # silence — keep monitoring
            except Exception:
                break


async def _speak_async(text: str):
    """Generates speech and plays it. Stops if interrupted."""
    global _interrupted
    output_file = "speech_output.mp3"

    try:
        communicate = edge_tts.Communicate(text, VOICE, rate=SPEED)
        await communicate.save(output_file)
    except Exception as e:
        print(f"[TTS Error]: {e}")
        return

    try:
        pygame.mixer.init()
        pygame.mixer.music.load(output_file)
        pygame.mixer.music.play()

        # Check every 100ms if interrupted
        while pygame.mixer.music.get_busy():
            if _interrupted:
                pygame.mixer.music.stop()
                print("\n [Agent interrupted]\n")
                break
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        pygame.mixer.quit()
    except Exception as e:
        print(f"[Audio Error]: {e}")

    try:
        os.remove(output_file)
    except:
        pass


def speak(text: str):
    """
    Speaks text with interrupt support.
    If user starts talking mid-speech → agent stops immediately.
    """
    global _interrupted, _listening_for_interrupt

    _interrupted = False
    _listening_for_interrupt = True

    # Start background interrupt listener thread
    interrupt_thread = threading.Thread(target=_interrupt_listener, daemon=True)
    interrupt_thread.start()

    # Speak (will stop early if interrupted)
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_speak_async(text))
        loop.close()
    except Exception as e:
        print(f"[Voice Error]: {e}")

    # Stop interrupt listener
    _listening_for_interrupt = False


def listen() -> str:
    """
    Listens from microphone and returns text.
    If agent was interrupted → listens immediately for the command.
    """
    global _interrupted
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 1.5

    with sr.Microphone() as source:
        if _interrupted:
            # User already started talking — listen right away, no noise adjustment
            print("🎤 Listening... (interrupted, capturing command)")
            _interrupted = False
        else:
            print("🎤 Listening... (speak now)")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)

        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
        except sr.WaitTimeoutError:
            return ""

    try:
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that. Please try again.")
        return ""
    except sr.RequestError:
        speak("Voice service unavailable. Check internet.")
        return ""

