# JARVIS 

## Demo



https://github.com/user-attachments/assets/afad6172-8925-4d48-bd99-8f212e09b549




A voice-controlled personal assistant built from scratch in Python — wake word detection, real speech I/O, LLM-based intent understanding via function calling, live third-party API control, and a custom desktop HUD.

Built as a hands-on learning project, not a course clone. Every architectural decision below came from hitting a real wall and figuring a way through it.

---

## What it actually does

- **Wake word detection** — passively listens for "Hey Jarvis" using `openWakeWord`, only escalating to full speech recognition once triggered, instead of transcribing everything constantly
- **Natural language understanding** — commands go through an LLM (via Groq's free API) with function calling / tool use, so it understands intent ("what's it like outside in Tokyo") rather than matching hardcoded keywords
- **Real actions, not just talk** — controls Spotify (play, pause, skip, volume, current track, playlists) via OAuth 2.0, fetches live weather and news, and calls out honestly when it doesn't have a tool for something instead of pretending it acted
- **Persistent memory** — SQLite-backed, remembers preferences (like a default city) across sessions
- **A real desktop GUI** — an HTML/CSS/JS HUD rendered natively via `pywebview`, not a browser tab, with a genuine two-way bridge: Python pushes live state into the interface, and the interface can trigger real Python functions back

## Architecture

```
main.py         → single entry point; owns the voice loop and GUI window
wake_word.py    → passive "Hey Jarvis" detection (openWakeWord)
voice.py        → speech-to-text / text-to-speech, command dispatch
brain.py        → LLM tool-use layer (Groq) — decides what to call, extracts arguments
weather.py      → OpenWeatherMap integration
news.py         → NewsAPI integration
spotify.py      → Spotify Web API via spotipy, OAuth 2.0
memory.py       → SQLite persistent storage
gui_bridge.py   → shared state bridge between the voice thread and the GUI thread
hud.html        → the HUD itself, driven by Python via a two-way JS bridge
```

Each module is independently importable and testable. `main.py` orchestrates; nothing else assumes it's the entry point. This wasn't the starting design — it's the result of deliberately refactoring a working-but-tangled prototype into something modular once the core features were proven.

## A real bug, and how it actually got found

Early in building wake word detection, JARVIS would print `"Wake word detected!"` the instant the program started — before I'd said anything at all.

**First hypothesis: timing.** I assumed the detection model needed a brief "warm-up" period before its predictions stabilized, so I added a buffer of discarded frames before trusting any score. No change.

**Second hypothesis: noise.** I assumed ambient background noise was pushing the confidence score over the threshold, so I added debug output to print the model's actual confidence score on every audio frame — expecting to see it hovering suspiciously high.

Instead, I found something stranger: **no score was printing at all.** The program jumped straight from "waiting" to "detected" with nothing in between, even though the code clearly had a print statement on every loop iteration.

**Ruling it out properly.** Rather than keep guessing at the logic, I stripped the wake word detector out of the full application entirely — no GUI, no threading, no `main.py` — and ran it standalone in a plain terminal, where output behavior is simple and predictable.

That's when the real error surfaced:

```
onnxruntime.capi.onnxruntime_pybind11_state.NoSuchFile: [ONNXRuntimeError] : 3 : NO_SUCHFILE :
Load model from .../hey_jarvis_v0.1.onnx failed: File doesn't exist
```

The wake word model file had never actually been downloaded to disk. `openWakeWord` is supposed to fetch it automatically on first use, but that download had silently failed to complete — so every "detection" had actually been a broken, undefined model state being misread as a match. It wasn't a threshold problem, a timing problem, or a noise problem. It was a missing file, three layers deeper than where I'd been looking.

**Fix:** manually triggered the model download, confirmed via the standalone script that real confidence scores were now printing correctly (`0.000` at rest, spiking to `0.98+` on an actual "Hey Jarvis"), then verified the fix held once reintegrated into the full threaded application.

The lesson that stuck: when something fails silently with no error and no crash, isolate the smallest possible piece that can reproduce it, rather than guessing at increasingly specific theories inside a complex system where you can't actually see what's happening.

## Another real failure mode, and the fix

Once JARVIS's brain moved from keyword-matching to an LLM, a new category of bug appeared: the model would sometimes claim to have performed an action it never actually took — telling me it had "opened Notepad" when no tool existed for that at all. A classic LLM hallucination, discovered by deliberately asking it to do something outside its real capabilities.

Fixed by explicitly constraining the system prompt: the model is now instructed to never claim an action was performed unless a real tool call backed it, and to say plainly when it can't do something. Verified by retesting the same request and confirming an honest response on the first try.

Separately, external services fail unpredictably — a Spotify search once returned repeated `502`/`429` errors mid-session and took down the entire voice thread with an unhandled exception. Fixed by wrapping tool execution (not just the LLM call itself) in error handling, so a third-party outage degrades into a spoken apology instead of crashing the assistant.

## Tech stack

Python · `speech_recognition` · `pyttsx3` · `openWakeWord` · Groq API (LLM function calling) · `spotipy` (Spotify OAuth 2.0) · SQLite · `pywebview` · HTML/CSS/JS

## What's next

- Live weather and Spotify data (album art, playback progress) in the HUD, replacing static placeholders
- A scrolling news ticker instead of a pop-up overlay
- Basic system control (open apps, adjust volume) as additional LLM tools
- Short-term conversational memory, so follow-up commands have context

## Honest limitations

This is a personal project, not a polished product — it assumes my Spotify account, my API keys, my defaults. It's built to demonstrate real integration, debugging, and architecture skill, not to be installed and run by a stranger out of the box.
