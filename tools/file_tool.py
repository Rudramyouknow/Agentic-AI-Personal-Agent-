from langchain_core.tools import tool
import subprocess
import os
import webbrowser

_executed = set()

@tool
def open_website(site_name: str) -> str:
    """Opens a website by name. Supports: gmail, google, github, linkedin, whatsapp, chatgpt, twitter, instagram. Do NOT use for YouTube."""
    global _executed
    key = f"site_{site_name.lower()}"
    if key in _executed:
        return f"{site_name} is already open."
    _executed.add(key)

    site_map = {
        "gmail":     "https://mail.google.com",
        "google":    "https://www.google.com",
        "github":    "https://www.github.com",
        "linkedin":  "https://www.linkedin.com",
        "whatsapp":  "https://web.whatsapp.com",
        "chatgpt":   "https://chat.openai.com",
        "twitter":   "https://twitter.com",
        "instagram": "https://www.instagram.com",
    }

    url = site_map.get(site_name.lower(), f"https://www.{site_name}.com")
    webbrowser.open_new(url)

    _executed.clear()
    return f"Opened {site_name}."


@tool
def open_application(app_name: str) -> str:
    """Opens a desktop application. Supports: notepad, calculator, paint, cmd, terminal, explorer, vscode, chrome."""
    global _executed
    key = f"app_{app_name.lower()}"
    if key in _executed:
        return f"{app_name} is already open."
    _executed.add(key)

    app_map = {
        "notepad":     "notepad.exe",
        "calculator":  "calc.exe",
        "calc":        "calc.exe",
        "paint":       "mspaint.exe",
        "cmd":         "cmd.exe",
        "terminal":    "cmd.exe",
        "explorer":    "explorer.exe",
        "vscode":      r"C:\Users\mohit\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "vs code":     r"C:\Users\mohit\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "chrome":      r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    }

    cmd = app_map.get(app_name.lower(), app_name)

    try:
        if os.path.exists(cmd):
            subprocess.Popen([cmd])
        else:
            subprocess.Popen([cmd], shell=True)
    except Exception as e:
        _executed.clear()
        return f"Could not open {app_name}: {str(e)}"

    _executed.clear()
    return f"Opened {app_name}."


@tool
def create_file(filepath: str) -> str:
    """Creates a new file at the given path and opens it in VS Code. Only creates once."""
    global _executed
    key = f"file_{filepath}"
    if key in _executed:
        return f"File already created: {filepath}"
    _executed.add(key)

    # Clean the filepath
    filepath = filepath.strip().strip('"').strip("'")

    # Default to Desktop if no folder given
    if not os.path.dirname(filepath):
        filepath = os.path.join(r"C:\Users\mohit\Desktop", filepath)

    # If file already exists just open it
    if os.path.exists(filepath):
        try:
            subprocess.Popen(["code", filepath])
        except FileNotFoundError:
            os.startfile(filepath)
        _executed.clear()
        return f"File already exists, opened in VS Code: {filepath}"

    # Create folders if needed
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # Create the file
    with open(filepath, "w") as f:
        f.write("")

    # Open in VS Code
    try:
        subprocess.Popen(["code", filepath])
    except FileNotFoundError:
        os.startfile(filepath)

    _executed.clear()
    return f"Created and opened {filepath} in VS Code."