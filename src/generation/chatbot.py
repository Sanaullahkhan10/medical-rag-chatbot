# Main chatbot: search, check, ask a model, return answer with sources
import re

from config import settings
from src.generation import llm, prompt
from src.retrieval.retriever import Retriever

FOLLOW_UP_WORDS = {"it", "its", "this", "these", "those", "they", "them"}


def contains_any(text, phrases):
    for phrase in phrases:
        if phrase in text.lower():
            return True
    return False


def is_follow_up(question):
    words = set(re.findall(r"[a-z]+", question.lower()))
    return bool(words & FOLLOW_UP_WORDS)             # e.g. "how is it treated?"


def make_search_query(question, history):
    if history and is_follow_up(question):
        topic_question = history[0]["question"]
        for chat in history:                         # keep the last question
            if not is_follow_up(chat["question"]):   # that named a topic
                topic_question = chat["question"]
        return topic_question + " " + question
    return question


def group_sources(results):
    sources = []                                     # one entry per topic
    for result in results:
        existing = None
        for source in sources:
            if source["title"] == result["title"]:
                existing = source
        if existing:
            existing["text"] += "\n" + result["text"]
        else:
            sources.append({"title": result["title"], "url": result["url"],
                            "text": result["text"]})
    return sources


class MedicalChatbot:
    def __init__(self):
        self.retriever = Retriever("improved")       # hybrid search + reranker

    def ask(self, question, history=None, provider="gemini"):
        history = history or []
        reply = {"answer": "", "sources": [], "model": "none",
                 "warning": "", "score": None, "error": ""}
        if contains_any(question, prompt.CRISIS_WORDS):     # safety comes first
            reply["answer"] = prompt.CRISIS_MESSAGE
            return reply
        if contains_any(question, prompt.URGENT_WORDS):
            reply["warning"] = prompt.URGENT_WARNING
        search_query = make_search_query(question, history)
        if search_query == question:                 # new topic, not a follow-up
            history = []                             # so do not send the old chat
        results = self.retriever.search(search_query)
        reply["score"] = results[0]["score"]
        if reply["score"] < settings.MIN_SCORE:             # nothing relevant
            reply["answer"] = prompt.NO_ANSWER
            return reply

        names = ["gemini", "ollama"]                        # try in this order
        if provider == "ollama":
            names = ["ollama"]
        for name in names:
            sources = group_sources(results[:settings.TOP_CHUNKS[name]])
            user_text = prompt.build_prompt(question, sources, history)
            try:
                if name == "gemini":
                    reply["answer"] = llm.ask_gemini(prompt.SYSTEM_PROMPT, user_text)
                    reply["model"] = settings.GEMINI_MODEL
                else:
                    reply["answer"] = llm.ask_ollama(prompt.SYSTEM_PROMPT, user_text)
                    reply["model"] = settings.OLLAMA_MODEL
                reply["sources"] = sources
                return reply
            except Exception as error:                      # remember why it failed
                reply["error"] += f"{name}: {error} "
        reply["answer"] = "No model is available. Check the internet or start Ollama."
        return reply

