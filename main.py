import webview
import gui_bridge
import datetime
from voice import speak, listen, process_command
from news import get_news
from weather import get_weather, get_weather_data
from spotify import get_current_track_data
from wake_word import wait_for_wake_word
from memory import get_last_briefing_data, set_last_briefing_date
from stocks import get_watchlist_quotes
import threading
import time
import os
import tts

CITY = "Hyderabad,PK"
FOLLOW_UP_SECONDS = 6

def maybe_give_morning_briefing():
    today = datetime.date.today().isoformat()
    if get_last_briefing_data() != today:
        weather = get_weather(CITY)
        news = get_news()
        briefing = "Good morning, sir. " + weather.replace("Sir, ", "").replace("sir, ", "") + " " + news
        speak(briefing)
        set_last_briefing_date(today)  

def poll_live_data():
    time.sleep(4)
    last_stock_poll = 60
    while not gui_bridge.stop_event.is_set():
        print(">>> Poll tick: weather")
        try:
            weather = get_weather_data(CITY)
            if weather:
                gui_bridge.update_weather(CITY, weather["temp"], weather["condition"])
        except Exception as e:
            print(">>> Weather poll failed:", e)

        time.sleep(0.3)

        print(">>> Poll tick: spotify")
        try:
            track = get_current_track_data()
            if track and track["is_playing"]:
                gui_bridge.update_track(track["name"], track["artist"], track["album_art"], track["progress_ms"], track["duration_ms"])
            elif track and not track["is_playing"]:
                gui_bridge.pause_track()
        except Exception as e:
            print(">>> Spotify poll failed:", e)

        last_stock_poll += 5 
        if last_stock_poll >= 60:
            time.sleep(0.3)
            print(">>> Poll tick: stocks")
            try:
                stocks = get_watchlist_quotes()
                print(">>> Stocks fetched:", stocks)
                gui_bridge.update_stocks(stocks)
            except Exception as e:
                print(">>> Stock poll failed:", e)
            last_stock_poll = 0
            
        time.sleep(5)

def run_voice_loop():
    speak("JARVIS is now online, sir.")
    while not gui_bridge.stop_event.is_set():
        gui_bridge.update_status("idle", "Say 'Hey Jarvis' to wake me.")
        print(">>> Waiting for wake word.")
        wait_for_wake_word()

        gui_bridge.update_status("listening", "Yes, sir?")
        print(">>> Wake word detected, now listening.")
        maybe_give_morning_briefing()

        command = listen()
        print(">>> Got command:", command)

        while command:
            keep_going = process_command(command)
            print(">>> Finished processing, keep_going=", keep_going)
            if not keep_going:
                gui_bridge.stop_event.set()
                break
            command = listen(timeout=FOLLOW_UP_SECONDS, announce=False)
            print(">>> Follow-up:", repr(command))
                
    gui_bridge.window.destroy()

class API:
    def get_news_now(self):
        result = get_news()
        speak(result)
        gui_bridge.show_news(result)

    def stop_jarvis(self):
        speak("Shutting down, sir.")
        gui_bridge.stop_event.set()

    def stop_speaking(self):
        print(">>> STOP button pressed")
        tts.stop()

if __name__ == "__main__":
    api = API()
    hud_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hud.html")
    window = webview.create_window(
        "JARVIS",
        hud_path,
        width=1200,
        height=800,
        background_color="#000000",
        js_api=api
    )
    gui_bridge.set_window(window)
    poll_thread = threading.Thread(target=poll_live_data, daemon=True)
    poll_thread.start()
    webview.start(run_voice_loop)