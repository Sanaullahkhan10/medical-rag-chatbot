# Rules and messages that control the answers
SYSTEM_PROMPT = """You are a careful medical information assistant.
Answer ONLY from the numbered sources and cite them like [1].
If the sources do not answer the question, say that you do not know.
Do not diagnose and do not give medicine doses. Use simple English, at most 150 words.
If symptoms could be serious, tell the user to see a doctor."""

NO_ANSWER = "I do not have reliable information about this in my medical sources."
CRISIS_MESSAGE = ("I am really sorry you are feeling this way. You deserve support right now. "
                  "Please call 1122 (rescue) or 115 (Edhi ambulance), go to the nearest "
                  "hospital, or tell someone you trust and ask them to stay with you.")
URGENT_WARNING = "This may be an emergency. Call 1122 or go to the nearest hospital now."
CRISIS_WORDS = ["suicid", "kill myself", "end my life", "want to die", "hurt myself",
                "self harm", "self-harm",
                "don't want to live", "dont want to live", "do not want to live",
                "no reason to live", "better off dead", "wish i was dead",
                "take my own life", "harm myself"]
URGENT_WORDS = ["chest pain", "chest feels", "cannot breathe", "can't breathe",
                "slurred speech", "face drooping", "unconscious", "severe bleeding"]


def build_prompt(question, sources, history):
    lines = []
    if history:                                      # short chat memory
        lines.append("Earlier question: " + history[-1]["question"])
        lines.append("Earlier answer: " + history[-1]["answer"][:400])
    lines.append("Sources:")
    number = 0
    for source in sources:
        number += 1
        lines.append(f"[{number}] {source['title']}: {source['text']}")
    lines.append("Question: " + question)
    return "\n".join(lines)
