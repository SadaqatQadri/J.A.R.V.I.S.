import os
import json
from groq import Groq
from dotenv import load_dotenv
from weather import get_weather
from news import get_news
from spotify import play_song, play_playlist, pause, resume, skip, previous, volume, current_track
from stocks import get_stock_quote
from datetime import datetime

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "The city to get weather for"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_news",
            "description": "Get top news headlines, optionally filtered by country and topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "country": {"type": "string", "description": "Two-letter country code, e.g. us, gb, pk"},
                    "topic": {
                        "type": "string",
                        "enum": ["business", "entertainment", "general", "health", "science", "sports", "technology"],
                        "description": "News category. Must be one of the listed values. If the user asks about something that doesn't clearly map to one of these (like a specific company, stock, or person), omit this field entirely and fetch general news headlines instead."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "play_song",
            "description": "Play a specific song on Spotify.",
            "parameters": {
                "type": "object",
                "properties": {"song_name": {"type": "string", "description": "Song title AND artist name if the user said one, e.g. 'Monster Skillet' or 'Bohemian Rhapsody Queen'. Never drop the artist."}},
                "required": ["song_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "play_playlist",
            "description": "Play a specific playlist on Spotify.",
            "parameters": {
                "type": "object",
                "properties": {"playlist_name": {"type": "string"}},
                "required": ["playlist_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {"name": "pause", "description": "Pause Spotify playback.", "parameters": {"type": "object", "properties": {}}}
    },
    {
        "type": "function",
        "function": {"name": "resume", "description": "Resume Spotify playback.", "parameters": {"type": "object", "properties": {}}}
    },
    {
        "type": "function",
        "function": {"name": "skip", "description": "Skip to the next track on Spotify.", "parameters": {"type": "object", "properties": {}}}
    },
    {
        "type": "function",
        "function": {"name": "previous", "description": "Go back to the previous track on Spotify.", "parameters": {"type": "object", "properties": {}}}
    },
    {
        "type": "function",
        "function": {
            "name": "set_volume",
            "description": "Set Spotify playback volume, 0-100.",
            "parameters": {
                "type": "object",
                "properties": {"level": {"type": "integer"}},
                "required": ["level"]
            }
        }
    },
    {
        "type": "function",
        "function": {"name": "current_track", "description": "Get the currently playing track on Spotify.", "parameters": {"type": "object", "properties": {}}}
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get the live price and today's change for a stock. Convert company names to their ticker symbol first, e.g. Nvidia -> NVDA, Apple -> AAPL, Tesla -> TSLA.",
            "parameters": {
                "type": "object",
                "properties": {"symbol": {"type": "string", "description": "Stock ticker symbol in capitals, e.g. NVDA"}},
                "required": ["symbol"]
            }
        }
    },
    {   
        "type": "function",
        "function": {
            "name": "shutdown_jarvis", "description": "Shut down JARVIS completely, including the GUI and voice loop, ending the session.", "parameters": {"type": "object", "properties": {}}
        }
    },

]

def call_function(name, input_data):
    if name == "get_weather":
        return get_weather(input_data["city"])
    elif name == "get_news":
        return get_news(input_data.get("country", "us"), input_data.get("topic"))
    elif name == "play_song":
        return play_song(input_data["song_name"])
    elif name == "play_playlist":
        return play_playlist(input_data["playlist_name"])
    elif name == "pause":
        return pause()
    elif name == "resume":
        return resume()
    elif name == "skip":
        return skip()
    elif name == "previous":
        return previous()
    elif name == "set_volume":
        return volume(input_data["level"])
    elif name == "current_track":
        return current_track()
    elif name == "get_stock_price":
        quote = get_stock_quote(input_data["symbol"].upper())
        if not quote:
            return "I couldn't find a price for " + input_data["symbol"] + ", sir."
        direction = "up" if quote["change"] >= 0 else "down"
        return (quote["symbol"] + " is trading at $" + str(quote["price"]) + ", " + direction + " "
                + str(abs(quote["change_percent"])) + " percent today.")
    elif name == "shutdown_jarvis":
            import gui_bridge
            gui_bridge.stop_event.set()
            return "Going to take a nap, sir. Goodbye."
    else:
        return "Unknown function."


SYSTEM_PROMPT = (
    "You are JARVIS, a personal voice assistant speaking out loud to your user, Sadaqat. "
    "Keep responses short, natural, and conversational, like a calm and capable butler AI. "
    "Address him as 'sir'. Use the available tools whenever the request involves weather, "
    "news, stock prices, or Spotify control. Only include tool arguments that are explicitly defined in "
    "the tool's schema, and only when the user's request actually specifies them. "
    "You must never claim to have performned an action unless you actually called a tool "
    "to do it. If the user asks for something you have no tool for, clearly and honestly "
    "say that you're not able to do that yet, rather than pretending you did. "
    "The user lives in Hyderabad, Pakistan. If he asks for the weather without naming a city, use exactly the city string 'Hyderabad,PK'. "
    "Never end a reply by offering further help or asking if there's anything else. "
    "If no tool applies, just respond conversationally."
)

conversation_history = []
MAX_HISTORY = 10

def think(user_text):
    global conversation_history

    conversation_history.append({"role": "user", "content": user_text})
    now = datetime.now().strftime("%A, %d %B %Y, %I:%M %p")
    system_text = SYSTEM_PROMPT + " The user's current local date and time is " + now + "."
    messages = [{"role": "system", "content": system_text}] + conversation_history

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=tools,
            tool_choice="auto",
            max_tokens=400
        )
    except Exception as e:
        print(">>> Groq error (first call):", repr(e))
        return "Sorry sir, I had trouble understanding that. Could you try rephrasing?"

    response_message = response.choices[0].message

    while response_message.tool_calls:
        messages.append({
            "role": "assistant",
            "content": response_message.content,
            "tool_calls": [tc.model_dump() for tc in response_message.tool_calls]
        })

        for tool_call in response_message.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            try:
                result = call_function(name, args)
            except Exception as e:
                print(">>> Tool error in", name, ":", repr(e))
                result = "Sorry sir, that service seems to be having trouble at the moment, please try again later."

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages,
                tools=tools,
                tool_choice="auto",
                max_tokens=400
            )
        except Exception as e:
            print(">>> Groq error (after tool):", repr(e))
            return "Sorry sir, something went wrong while I was trying to process your request. Could you try again?"

        response_message = response.choices[0].message

    final_text = response_message.content
    conversation_history.append({"role": "assistant", "content": final_text})

    if len(conversation_history) > MAX_HISTORY:
        conversation_history = conversation_history[-MAX_HISTORY:]

    return final_text