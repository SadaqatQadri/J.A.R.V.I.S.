import json
import threading

window = None
stop_event = threading.Event()

def set_window(w):
    global window
    window = w

def update_status(state, text=""):
    if window:
        window.evaluate_js(f"setState({json.dumps(state)}, {json.dumps(text)})")

def update_weather(city, temp, condition):
    if window:
        window.evaluate_js(f"updateWeather({json.dumps(city)}, {json.dumps(temp)}, {json.dumps(condition)})")

def update_track(name, artist, album_art, progress_ms, duration_ms):
    if window:
        window.evaluate_js(f"updateTrack({json.dumps(name)}, {json.dumps(artist)}, {json.dumps(album_art)}, {json.dumps(progress_ms)}, {json.dumps(duration_ms)})")
def pause_track():
    if window:
        window.evaluate_js("pauseLocalTicker()")
def show_news(text):
    if window:
        window.evaluate_js(f"renderNewsTicker({json.dumps(text)})")

def update_stocks(quotes):
    if window:
        window.evaluate_js(f"updateStocks({json.dumps(quotes)})")