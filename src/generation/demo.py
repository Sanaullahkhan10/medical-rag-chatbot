# Quick test of the whole chatbot in the terminal
import sys
import time

from src.generation.chatbot import MedicalChatbot


def show(bot, question, history, provider="gemini"):
    start = time.time()
    reply = bot.ask(question, history, provider)
    titles = []
    for source in reply["sources"]:
        titles.append(source["title"])
    print(f"\nQ: {question}")
    print(f"model={reply['model']} score={round(reply['score'] or 0, 1)} time={time.time() - start:.1f}s")
    print(reply["warning"], reply["answer"])
    print("Sources:", ", ".join(titles))
    if reply["error"]:
        print("ERROR:", reply["error"])
    history.append({"question": question, "answer": reply["answer"]})
    return reply


def main():
    bot = MedicalChatbot()
    history = []
    first = show(bot, "why am I always thirsty and peeing a lot", history)
    show(bot, "how is it treated?", history)
    show(bot, "who won the cricket world cup", [])
    show(bot, "how can I prevent malaria", [], "ollama")
    if not first["model"].startswith("gemini"):
        sys.exit(1)                                  # Gemini failed: step not done


if __name__ == "__main__":
    main()
