from langchain_core.tools import tool
import subprocess
import os
import webbrowser
import urllib.parse
import datetime
import threading

# ─────────────────────────────────────────
# 1. GOOGLE SEARCH
# ─────────────────────────────────────────
@tool
def google_search(query: str) -> str:
    """Searches Google for any query."""
    url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
    webbrowser.open_new(url)
    return f"Searched Google for: {query}"


# ─────────────────────────────────────────
# 2. TAKE SCREENSHOT
# ─────────────────────────────────────────
@tool
def take_screenshot() -> str:
    """Takes a screenshot and saves it to the Desktop."""
    try:
        import pyautogui
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = rf"C:\Users\mohit\Desktop\screenshot_{timestamp}.png"
        pyautogui.screenshot(path)
        return f"Screenshot saved to Desktop: screenshot_{timestamp}.png"
    except Exception as e:
        return f"Screenshot failed: {str(e)}"


# ─────────────────────────────────────────
# 3. SET REMINDER
# ─────────────────────────────────────────
@tool
def set_reminder(message: str, minutes: int) -> str:
    """Sets a reminder that speaks after given minutes. Example: message='Meeting', minutes=5"""
    def remind():
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(f"Reminder: {message}")
            engine.runAndWait()
        except:
            pass
        # Also show a popup
        subprocess.Popen([
            "powershell", "-Command",
            f'Add-Type -AssemblyName PresentationFramework;'
            f'[System.Windows.MessageBox]::Show("Reminder: {message}")'
        ])
    timer = threading.Timer(minutes * 60, remind)
    timer.daemon = True
    timer.start()
    return f"Reminder set! I will remind you about '{message}' in {minutes} minute(s)."


# ─────────────────────────────────────────
# 4. GET DATE AND TIME
# ─────────────────────────────────────────
@tool
def get_datetime(query: str = "") -> str:
    """Returns the current date and time."""
    now = datetime.datetime.now()
    return f"Current date and time: {now.strftime('%A, %B %d %Y at %I:%M %p')}"


# ─────────────────────────────────────────
# 5. BATTERY STATUS
# ─────────────────────────────────────────
@tool
def get_battery_status(query: str = "") -> str:
    """Returns the current battery percentage and charging status."""
    try:
        import psutil
        battery = psutil.sensors_battery()
        if battery is None:
            return "No battery found (desktop PC)."
        percent = battery.percent
        charging = "Charging" if battery.power_plugged else "Not charging"
        return f"Battery: {percent:.0f}% — {charging}"
    except Exception as e:
        return f"Could not get battery status: {str(e)}"


# ─────────────────────────────────────────
# 6. WEATHER
# ─────────────────────────────────────────
@tool
def get_weather(city: str) -> str:
    """Opens weather information for a given city in the browser."""
    url = f"https://www.google.com/search?q=weather+in+{urllib.parse.quote(city)}"
    webbrowser.open_new(url)
    return f"Opened weather for {city}."


# ─────────────────────────────────────────
# 7. OPEN FILE OR FOLDER
# ─────────────────────────────────────────
@tool
def open_file_or_folder(path: str) -> str:
    """Opens a file or folder in Windows Explorer or default app."""
    path = path.strip().strip('"')
    if os.path.exists(path):
        os.startfile(path)
        return f"Opened: {path}"
    else:
        return f"Path not found: {path}"


# ─────────────────────────────────────────
# 8. SYSTEM VOLUME CONTROL
# ─────────────────────────────────────────
@tool
def control_volume(action: str) -> str:
    """Controls system volume. Actions: mute, unmute, up, down."""
    import ctypes
    action = action.lower().strip()

    scripts = {
        "mute":   "(New-Object -com wscript.shell).SendKeys([char]173)",
        "unmute": "(New-Object -com wscript.shell).SendKeys([char]173)",
        "up":     "(New-Object -com wscript.shell).SendKeys([char]175)",
        "down":   "(New-Object -com wscript.shell).SendKeys([char]174)",
    }

    if action not in scripts:
        return f"Unknown action '{action}'. Use: mute, unmute, up, down."

    subprocess.Popen(["powershell", "-Command", scripts[action]])
    return f"Volume {action} applied."


# ─────────────────────────────────────────
# 9. LOCK COMPUTER
# ─────────────────────────────────────────
@tool
def lock_computer(query: str = "") -> str:
    """Locks the computer screen immediately."""
    subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
    return "Computer locked."


# ─────────────────────────────────────────
# 10. CLIPBOARD COPY
# ─────────────────────────────────────────
@tool
def copy_to_clipboard(text: str) -> str:
    """Copies given text to the clipboard."""
    subprocess.run(["powershell", "-Command", f"Set-Clipboard -Value '{text}'"])
    return f"Copied to clipboard: {text}"