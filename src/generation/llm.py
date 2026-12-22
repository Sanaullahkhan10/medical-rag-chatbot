# Talks to the models: Gemini (online) and Ollama (offline)
import re

import requests

from config import settings


def read_api_key():
    if settings.ENV_FILE.exists():
        for line in settings.ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip()
    return ""


def ask_gemini(system, user_text):
    key = read_api_key()
    if not key:
        raise RuntimeError("API key not found in .env")
    url = f"{settings.GEMINI_URL}/{settings.GEMINI_MODEL}:generateContent"
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user_text}]}],
            "generationConfig": {"maxOutputTokens": 1024}}
    response = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=40)
    if response.status_code != 200:                  # show why it failed
        raise RuntimeError(f"{response.status_code}: {response.text[:300]}")
    text = ""
    for part in response.json()["candidates"][0]["content"]["parts"]:
        text += part.get("text", "")                 # join the answer pieces
    if not text:
        raise RuntimeError("empty answer")
    return text.strip()


def remove_repeats(text):
    seen = set()
    new_lines = []
    for line in text.split("\n"):
        kept = []
        for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
            key = sentence.lower()
            if len(key) > 20 and key in seen:        # model already said this
                continue
            seen.add(key)
            kept.append(sentence)
        if kept:
            new_lines.append(" ".join(kept))
    return "\n".join(new_lines).strip()


def ask_ollama(system, user_text):
    body = {"model": settings.OLLAMA_MODEL, "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0.2, "num_predict": 250, "num_ctx": 4096,
                        "repeat_penalty": 1.15, "repeat_last_n": 256},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user_text}]}
    response = requests.post(settings.OLLAMA_URL, json=body, timeout=300)
    response.raise_for_status()                      # stop on error
    data = response.json()
    text = data["message"]["content"].strip()
    if data.get("done_reason") == "length":          # cut off: end at a full sentence
        end = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
        if end > 0:
            text = text[:end + 1]
    return remove_repeats(text)
