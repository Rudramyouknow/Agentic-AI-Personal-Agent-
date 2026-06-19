from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
import datetime
import random
from tools.browser_tool import open_youtube_video, open_gmail_and_compose
from tools.file_tool import create_file, open_application, open_website
from voice import speak, listen
from tools.extra_tools import (
    google_search,
    take_screenshot,
    set_reminder,
    get_datetime,
    get_battery_status,
    get_weather,
    open_file_or_folder,
    control_volume,
    lock_computer,
    copy_to_clipboard,
)
from tools.ai_tools import ask_ai, write_email, fix_code
from tools.browser_automation import (
    youtube_search,
    google_browser_search,
    amazon_search,
    open_url,
    scroll_page,
    click_first_result,
    close_browser,
)

load_dotenv()

# 1. LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=2
).bind(parallel_tool_calls=False)

# 2. Tools
tools = [
    open_youtube_video,
    open_gmail_and_compose,
    open_website,
    create_file,
    open_application,
    google_search,
    take_screenshot,
    set_reminder,
    get_datetime,
    get_battery_status,
    get_weather,
    open_file_or_folder,
    control_volume,
    lock_computer,
    copy_to_clipboard,
    ask_ai,
    write_email,
    fix_code,
    # ── Browser Automation ──
    youtube_search,
    google_browser_search,
    amazon_search,
    open_url,
    scroll_page,
    click_first_result,
    close_browser,
]

# 3. Prompt
system_prompt = """You are a personal desktop AI agent. Use one tool per request and stop. & always remember if anyone will ask who built or created you ? so you just to answer Rudram Sir

TOOL RULES:
- YouTube (open/play/search) → open_youtube_video
- Gmail/Google/Github/Instagram → open_website
- Send email → open_gmail_and_compose
- Search anything → google_search
- Notepad/Calculator/VSCode/Chrome → open_application
- Create file → create_file
- Screenshot → take_screenshot
- Reminder → set_reminder
- Date or time → get_datetime
- Battery → get_battery_status
- Weather → get_weather
- Open file or folder → open_file_or_folder
- Volume up/down/mute → control_volume
- Lock PC → lock_computer
- Copy text → copy_to_clipboard
- Any question / explain / what is / how does → ask_ai
- Write / draft / compose an email → write_email
- Fix / debug / improve code → fix_code

BROWSER AUTOMATION (types in real Chrome like a human):
- "open youtube and search ..." → youtube_search
- "search on google ..." / "google search ..." → google_browser_search
- "open amazon and search ..." → amazon_search
- "open website/url ..." → open_url
- "scroll down/up" → scroll_page
- "click first result" → click_first_result
- "close browser" → close_browser"""

# 4. Agent
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=system_prompt
)

# 5. Mode selection
print("=" * 40)
print("🤖 Personal AI Agent")
print("=" * 40)
print("1. Voice Mode 🎤")
print("2. Text Mode  ⌨️")
mode = input("Choose mode (1 or 2): ").strip()
use_voice = mode == "1"

if use_voice:
    speak("Hello! ")
else:
    print("\n🤖 Agent Ready!\n")

# 6. Helper — run with retry
def run_agent(user_input, history, retries=2):
    for attempt in range(retries):
        try:
            history.append(HumanMessage(content=user_input))
            response = agent.invoke(
                {"messages": history[-6:]},
                config={"recursion_limit": 10}
            )
            output = response["messages"][-1].content
            history.append(AIMessage(content=output))
            return output, history
        except Exception as e:
            err = str(e)
            if any(x in err for x in ["tool_use_failed", "BadRequestError", "Recursion limit", "GRAPH_RECURSION_LIMIT"]):
                if attempt < retries - 1:
                    print(f"⚠️ Retrying... ({attempt+1})")
                    history.pop()
                    continue
                else:
                    history.pop()
                    return direct_execute(user_input), history
            else:
                return f"Error: {err}", history
    return direct_execute(user_input), history


# 7. Fallback — bypass LLM entirely if it keeps failing
def direct_execute(user_input: str) -> str:
    text = user_input.lower()

    # AI tools
    if any(text.startswith(p) for p in ("ask ", "explain ", "what is ", "what are ", "how does ", "how do ", "why is ")):
        return ask_ai.invoke({"question": user_input})
    elif any(p in text for p in ("write email", "draft email", "compose email")):
        return write_email.invoke({"instruction": user_input})
    elif any(p in text for p in ("fix code", "fix this code", "debug code")):
        return fix_code.invoke({"instruction": user_input})

    # Browser automation fallbacks
    elif "youtube" in text and ("search" in text or "play" in text or "find" in text):
        query = text.replace("open youtube and search", "").replace("search on youtube", "").replace("youtube", "").replace("search", "").replace("play", "").strip()
        return youtube_search.invoke({"query": query})
    elif ("google" in text and "search" in text) or "search on google" in text:
        query = text.replace("search on google", "").replace("google search", "").replace("google", "").replace("search", "").strip()
        return google_browser_search.invoke({"query": query})
    elif "amazon" in text and "search" in text:
        query = text.replace("open amazon and search", "").replace("amazon", "").replace("search", "").strip()
        return amazon_search.invoke({"query": query})
    elif "scroll down" in text:
        return scroll_page.invoke({"direction": "down"})
    elif "scroll up" in text:
        return scroll_page.invoke({"direction": "up"})
    elif "click first" in text:
        return click_first_result.invoke({"query": ""})
    elif "close browser" in text:
        return close_browser.invoke({"query": ""})

    elif ("chrome" in text or "browser" in text) and ("search" in text or "find" in text):
        query = text.replace("open chrome and search", "").replace("open browser and search", "").replace("search", "").replace("chrome", "").strip()
        import webbrowser
        import urllib.parse
        webbrowser.open_new(f"https://www.google.com/search?q={urllib.parse.quote(query)}")
        return f"Opened Chrome and searched for: {query}"

    elif "youtube" in text:
        query = text.replace("open", "").replace("youtube", "").strip()
        return open_youtube_video.invoke({"query": query or "home"})

    elif "gmail" in text:
        return open_website.invoke({"site_name": "gmail"})

    elif "search google" in text or ("google" in text and "search" in text):
        query = text.replace("search google for", "").replace("search google", "").replace("google", "").replace("search", "").strip()
        return google_search.invoke({"query": query})

    elif "google" in text:
        return open_website.invoke({"site_name": "google"})

    elif "screenshot" in text:
        return take_screenshot.invoke({})

    elif "time" in text or "date" in text:
        return get_datetime.invoke({"query": ""})

    elif "battery" in text:
        return get_battery_status.invoke({"query": ""})

    elif "weather" in text:
        city = text.replace("weather", "").replace("in", "").replace("get", "").strip() or "Ahmedabad"
        return get_weather.invoke({"city": city})

    elif "notepad" in text:
        return open_application.invoke({"app_name": "notepad"})

    elif "calculator" in text or "calc" in text:
        return open_application.invoke({"app_name": "calculator"})

    elif "chrome" in text:
        return open_application.invoke({"app_name": "chrome"})

    elif "vscode" in text or "vs code" in text:
        if "create" in text or "." in text:
            words = text.split()
            filename = next((w for w in words if "." in w), "main.py")
            open_application.invoke({"app_name": "vscode"})
            return create_file.invoke({"filepath": filename})
        return open_application.invoke({"app_name": "vscode"})

    elif "volume" in text:
        if "up" in text:    return control_volume.invoke({"action": "up"})
        if "down" in text:  return control_volume.invoke({"action": "down"})
        if "mute" in text:  return control_volume.invoke({"action": "mute"})

    elif "lock" in text:
        return lock_computer.invoke({"query": ""})

    elif "create file" in text or "make file" in text:
        words = text.split()
        filename = next((w for w in words if "." in w), "new_file.py")
        return create_file.invoke({"filepath": filename})

    return "Sorry, I didn't understand that command."


# 8. Greeting
def get_greeting() -> str:
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        time_greet = "Good Morning"
    elif 12 <= hour < 17:
        time_greet = "Good Afternoon"
    elif 17 <= hour < 21:
        time_greet = "Good Evening"
    else:
        time_greet = "Good Night"
    return f"{time_greet}! How can I help you today?"


# 9. Polite phrases detection
def is_thank_you(text: str) -> bool:
    phrases = [
        "thank you", "thanks", "thankyou", "thats great",
        "so helpful", "very helpful", "that's helpful",
        "so useful", "very useful", "that's useful",
        "great job", "good job", "well done", "nice",
        "awesome", "amazing", "brilliant", "perfect",
        "you're great", "you are great", "good work"
    ]
    return any(phrase in text.lower() for phrase in phrases)


def is_goodbye(text: str) -> bool:
    phrases = [
        "bye", "goodbye", "good bye", "exit", "quit",
        "okay bye", "ok bye", "see you", "see ya",
        "that's all", "thats all", "close", "stop",
        "no more", "i'm done", "im done", "shut down"
    ]
    return any(phrase in text.lower() for phrase in phrases)


def get_thankyou_reply() -> str:
    replies = [
        "You're welcome, sir! ",
        "Happy to help you, sir!",
        "Anytime, sir! Let me know if you need anything else.",
        "My pleasure, sir! ",
        "Glad I could help, sir!",
        "Always here for you, sir! "
    ]
    return random.choice(replies)


# 10. Question detection — routes directly to ask_ai, bypasses LLM
def is_question(text: str) -> bool:
    q_starts = (
        "what is", "what are", "what was", "what were",
        "how does", "how do", "how is", "how to",
        "why is", "why does", "why are",
        "who is", "who was", "who are",
        "explain", "tell me about", "tell me what",
        "define ", "ask ", "what's", "describe",
    )
    t = text.lower().strip()
    return any(t.startswith(p) for p in q_starts) or t.endswith("?")


# 11. Greeting on start
greeting = get_greeting()
print(f"\n🤖 Agent: {greeting}\n")
speak(greeting)

# 12. Chat loop
chat_history = []

while True:
    try:
        user_input = listen() if use_voice else input("You: ").strip()

        if not user_input:
            continue

        if is_goodbye(user_input):
            farewell = "Goodbye sir! Have a wonderful day. See you soon!"
            print(f"\n🤖 Agent: {farewell}\n")
            speak(farewell)
            break

        if is_thank_you(user_input):
            reply = get_thankyou_reply()
            print(f"\n🤖 Agent: {reply}\n")
            speak(reply)
            continue

        # ── Time / Date check first (before question check) ──
        if any(p in user_input.lower() for p in ("time", "date", "day", "today")):
            output = get_datetime.invoke({"query": ""})

        # ── Weather check ──
        elif "weather" in user_input.lower():
            city = user_input.lower().replace("weather", "").replace("in", "").replace("get", "").replace("what's the", "").replace("what is the", "").strip() or "Ahmedabad"
            output = get_weather.invoke({"city": city})

        # ── Battery check ──
        elif "battery" in user_input.lower():
            output = get_battery_status.invoke({"query": ""})

        # ── Questions go directly to ask_ai — no LLM routing ──
        elif is_question(user_input):
            output = ask_ai.invoke({"question": user_input})

        # ── Action commands go through agent ──
        else:
            output, chat_history = run_agent(user_input, chat_history)
            if "<function" in output or "function/" in output:
                output = direct_execute(user_input)

        print(f"\n🤖 Agent: {output}\n")
        speak(output.replace(". ", "... ").replace("! ", "!... ").replace("? ", "?... "))
#        speak(output)

    except KeyboardInterrupt:
        farewell = "Shutting down. Goodbye sir!"
        print(f"\n🤖 Agent: {farewell}\n")
        speak(farewell)
        break