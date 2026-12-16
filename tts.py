import asyncio
import os
import tempfile
import threading

import edge_tts
import pygame

VOICE = "en-GB-RyanNeural"
RATE = "-3%"
PITCH = "-8Hz"
_AUDIO_PATH = os.path.join(tempfile.gettempdir(), "jarvis_voice.mp3")

_mixer_ready = False
_lock = threading.Lock()

def _ensure_mixer():
    global _mixer_ready
    if not _mixer_ready:
        pygame.mixer.init()
        _mixer_ready = True

async def _synthesize(text, path):
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
    await communicate.save(path)

def speak_text(text):
    """Speak using the neural voice. True if it worked, False if it failed"""
    try:
        with _lock:
            _ensure_mixer()
            pygame.mixer.music.unload()
            asyncio.run(_synthesize(text, _AUDIO_PATH))
            pygame.mixer.music.load(_AUDIO_PATH)
            pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(50)
        return True
    except Exception as e:
        print(">>> Neural voice failed:", repr(e))
        return False

def stop():
    try: 
        pygame.mixer.music.stop()
        print(">>> tts.stop() ran, still busy:", pygame.mixer.music.get_busy())
    except Exception as e:
        print(">>> tts.stop() failed:", repr(e))
        pass

if __name__ == "__main__":
    ok = speak_text("Good evening, sir. All systems are online.")
    print("Worked:", ok)