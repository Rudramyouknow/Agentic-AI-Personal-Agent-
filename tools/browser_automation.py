# tools/browser_automation.py
# Selenium Browser Automation — types in real Chrome like a human

from langchain_core.tools import tool
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import random

# ─────────────────────────────────────────────
# Shared driver (keeps browser open across calls)
# ─────────────────────────────────────────────
_driver = None

def get_driver():
    """Returns existing browser or opens a new one. Auto-recovers if browser was closed."""
    global _driver
    if _driver is not None:
        try:
            # Check if session is still alive
            _ = _driver.window_handles
        except Exception:
            # Browser was closed — reset and reopen
            _driver = None

    if _driver is None:
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_experimental_option("detach", True)
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        _driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
    return _driver

def human_type(element, text: str):
    """Types text slowly like a human with random delays."""
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.05, 0.15))  # random delay between keystrokes


# ══════════════════════════════════════════════
# 1. YOUTUBE SEARCH
# ══════════════════════════════════════════════
@tool
def youtube_search(query: str) -> str:
    """
    Opens YouTube in real Chrome browser and types the search query like a human.
    Example: 'Indian songs', 'lofi music', 'Python tutorial'
    """
    try:
        driver = get_driver()
        driver.get("https://www.youtube.com")
        time.sleep(2)

        # Find search box and type like human
        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "search_query"))
        )
        search_box.click()
        time.sleep(0.3)
        human_type(search_box, query)
        time.sleep(0.5)
        search_box.send_keys(Keys.RETURN)

        return f"Searched YouTube for: '{query}'"
    except Exception as e:
        return f"YouTube search failed: {str(e)}"


# ══════════════════════════════════════════════
# 2. GOOGLE SEARCH
# ══════════════════════════════════════════════
@tool
def google_browser_search(query: str) -> str:
    """
    Opens Google in real Chrome browser and types the search query like a human.
    Example: 'temperature of Vadodara', 'best restaurants near me'
    Use this when user says 'search on google' or 'google search for ...'
    """
    try:
        driver = get_driver()
        driver.get("https://www.google.com")
        time.sleep(2)

        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        search_box.click()
        time.sleep(0.3)
        human_type(search_box, query)
        time.sleep(0.5)
        search_box.send_keys(Keys.RETURN)

        return f"Searched Google for: '{query}'"
    except Exception as e:
        return f"Google search failed: {str(e)}"


# ══════════════════════════════════════════════
# 3. AMAZON SEARCH
# ══════════════════════════════════════════════
@tool
def amazon_search(query: str) -> str:
    """
    Opens Amazon in real Chrome browser and searches for a product like a human.
    Example: 'wireless earphones under 1000', 'laptop stand'
    """
    try:
        driver = get_driver()
        driver.get("https://www.amazon.in")
        time.sleep(2)

        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "twotabsearchtextbox"))
        )
        search_box.click()
        time.sleep(0.3)
        human_type(search_box, query)
        time.sleep(0.5)
        search_box.send_keys(Keys.RETURN)

        return f"Searched Amazon for: '{query}'"
    except Exception as e:
        return f"Amazon search failed: {str(e)}"


# ══════════════════════════════════════════════
# 4. OPEN ANY WEBSITE
# ══════════════════════════════════════════════
@tool
def open_url(url: str) -> str:
    """
    Opens any URL directly in the real Chrome browser.
    Example: 'https://github.com', 'https://instagram.com'
    Always include https://
    """
    try:
        driver = get_driver()
        if not url.startswith("http"):
            url = "https://" + url
        driver.get(url)
        time.sleep(2)
        return f"Opened: {url}"
    except Exception as e:
        return f"Open URL failed: {str(e)}"


# ══════════════════════════════════════════════
# 5. SCROLL PAGE
# ══════════════════════════════════════════════
@tool
def scroll_page(direction: str) -> str:
    """
    Scrolls the current browser page up or down.
    direction: 'down' or 'up'
    Example: 'scroll down', 'scroll up'
    """
    try:
        driver = get_driver()
        if direction.lower() == "down":
            driver.execute_script("window.scrollBy(0, 600);")
            return "Scrolled down"
        else:
            driver.execute_script("window.scrollBy(0, -600);")
            return "Scrolled up"
    except Exception as e:
        return f"Scroll failed: {str(e)}"


# ══════════════════════════════════════════════
# 6. CLICK FIRST RESULT
# ══════════════════════════════════════════════
@tool
def click_first_result(query: str = "") -> str:
    """
    Clicks the first search result on Google or YouTube.
    Use after a search to open the top result.
    Example: 'click first result'
    """
    try:
        driver = get_driver()
        time.sleep(1)

        current_url = driver.current_url

        if "youtube.com" in current_url:
            # Click first video result
            first = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "ytd-video-renderer a#video-title"))
            )
        else:
            # Click first Google result
            first = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "h3"))
            )

        first.click()
        return "✅ Clicked the first result"
    except Exception as e:
        return f"Click failed: {str(e)}"


# ══════════════════════════════════════════════
# 7. CLOSE BROWSER
# ══════════════════════════════════════════════
@tool
def close_browser(query: str = "") -> str:
    """
    Closes the automated Chrome browser window.
    Example: 'close browser'
    """
    global _driver
    try:
        if _driver:
            _driver.quit()
            _driver = None
        return "Browser closed"
    except Exception as e:
        return f"Close browser failed: {str(e)}"