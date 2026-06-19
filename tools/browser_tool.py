from langchain_core.tools import tool
import webbrowser
import urllib.parse

_executed = set()

@tool
def open_youtube_video(query: str) -> str:
    """Opens YouTube. Pass a search term to search for a video, or pass 'home' to open the homepage."""
    global _executed
    if "youtube" in _executed:
        return "YouTube is already open."
    _executed.add("youtube")

    # Clean accidental URLs passed as query
    query = query.strip()
    for unwanted in ["https://", "http://", "www.youtube.com", "youtube.com"]:
        query = query.replace(unwanted, "").strip()

    if not query or query.lower() in ["home", "youtube", "open", ""]:
        webbrowser.open_new("https://www.youtube.com")
        _executed.clear()
        return "Opened YouTube homepage."
    else:
        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        webbrowser.open_new(url)
        _executed.clear()
        return f"Searched YouTube for: {query}"


@tool
def open_gmail_and_compose(recipient_email: str, subject: str, body: str) -> str:
    """Opens Gmail compose window in browser with recipient, subject and body filled. Use only when sending an email."""
    global _executed
    if "gmail_compose" in _executed:
        return "Gmail compose is already open."
    _executed.add("gmail_compose")

    subject_encoded = urllib.parse.quote(subject)
    body_encoded = urllib.parse.quote(body)
    url = f"https://mail.google.com/mail/?view=cm&to={recipient_email}&su={subject_encoded}&body={body_encoded}"
    webbrowser.open_new(url)

    _executed.clear()
    return f"Opened Gmail compose for {recipient_email}."