# tools/ai_tools.py
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
import pyperclip

load_dotenv()

_llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.7,
    max_tokens=1024,
)


# ── 1. ASK AI ──
@tool
def ask_ai(question: str) -> str:
    """
    Ask the AI any question and get a detailed answer.
    Use for: explanations, definitions, how-to, general knowledge, coding help, math, science.
    Example: 'Explain machine learning in simple terms'
    """
    try:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a brilliant personal AI assistant. "
                    "Answer clearly and concisely. "
                    "Always reply in 1-2 lines only. "
                    "Be concise and to the point. No long explanations."
                ),
            },
            {"role": "user", "content": question},
        ]
        response = _llm.invoke(messages)
        return response.content.strip()
    except Exception as e:
        return f"Ask AI failed: {str(e)}"


# ── 2. WRITE EMAIL ──
@tool
def write_email(instruction: str) -> str:
    """
    Writes a professional email using AI based on your instruction.
    Provide: recipient, topic/purpose, and optional tone (formal/casual).
    Example: 'Write a formal email to my manager requesting 2 days leave next Friday'
    Example: 'Write a casual email to John about postponing our meeting'
    The drafted email is also copied to your clipboard automatically.
    """
    try:
        prompt = f"""
You are an expert email writer. Write a complete email based on this instruction:

Instruction: {instruction}

Rules:
- Include: Subject line, greeting, body, closing, and signature "Best regards, Mohit"
- Match the tone requested (formal/casual). Default to formal if not specified.
- Be concise, polite, and clear.
- Format exactly like this:

Subject: [subject here]

[Full email body here]
"""
        messages = [
            {"role": "system", "content": "You are a professional email writer."},
            {"role": "user", "content": prompt},
        ]
        response = _llm.invoke(messages)
        email_text = response.content.strip()

        try:
            pyperclip.copy(email_text)
            clipboard_note = "\n\n📋 Email copied to clipboard!"
        except Exception:
            clipboard_note = ""

        return email_text + clipboard_note

    except Exception as e:
        return f"Write Email failed: {str(e)}"


# ── 3. FIX CODE ──
@tool
def fix_code(instruction: str) -> str:
    """
    Fixes, improves, or debugs code using AI.
    Options:
      - Provide a file path: 'fix code in C:/Users/mohit/Desktop/main.py'
      - Paste code directly: 'fix this code: <paste code here>'
      - Fix clipboard code: 'fix code from clipboard'
    Fixed code is saved back to the file (if path given) and copied to clipboard.
    """
    try:
        code_content = ""
        file_path = None
        instruction_lower = instruction.lower()

        # Case 1: Read from clipboard
        if "clipboard" in instruction_lower:
            try:
                code_content = pyperclip.paste()
                if not code_content.strip():
                    return "Clipboard is empty. Please copy some code first."
            except Exception:
                return "Could not read from clipboard."

        else:
            # Case 2: Read from file path
            import re
            path_match = re.search(
                r'[A-Za-z]:\\[^\s"\']+|/(?:home|Users|mnt|tmp)/[^\s"\']+',
                instruction
            )
            if path_match:
                file_path = path_match.group().strip().strip('"').strip("'")
                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8") as f:
                        code_content = f.read()
                else:
                    return f"File not found: {file_path}"
            else:
                # Case 3: Code pasted inline
                for prefix in ["fix this code:", "fix code:", "fix:"]:
                    if instruction_lower.startswith(prefix):
                        code_content = instruction[len(prefix):].strip()
                        break
                if not code_content:
                    code_content = instruction

        if not code_content.strip():
            return "No code found. Provide a file path, paste code, or say 'fix code from clipboard'."

        prompt = f"""
You are an expert programmer. Analyze the following code:

```
{code_content}
```

1. Identify all bugs, errors, or bad practices
2. Provide the COMPLETE fixed version
3. List what you changed and why (brief bullets)

Format exactly like this:

## Fixed Code:
```python
[complete fixed code here]
```

## Changes Made:
- [change 1]
- [change 2]
"""
        messages = [
            {"role": "system", "content": "You are a senior software engineer and debugger."},
            {"role": "user", "content": prompt},
        ]
        response = _llm.invoke(messages)
        result = response.content.strip()

        # Extract fixed code block, save to file and copy to clipboard
        import re as re2
        code_block = re2.search(r"```(?:python|javascript|java|cpp|c|)?\n(.*?)```", result, re2.DOTALL)
        if code_block:
            fixed_code = code_block.group(1).strip()

            if file_path:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(fixed_code)
                save_note = f"\n\n💾 Fixed code saved to: {file_path}"
            else:
                save_note = ""

            try:
                pyperclip.copy(fixed_code)
                clipboard_note = "\n📋 Fixed code copied to clipboard!"
            except Exception:
                clipboard_note = ""

            return result + save_note + clipboard_note

        return result

    except Exception as e:
        return f"Fix Code failed: {str(e)}"