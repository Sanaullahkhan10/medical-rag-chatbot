# Measures search quality on the test questions
import time

from config import settings
from src.ingestion.chunking import load_documents
from src.retrieval.retriever import Retriever

QUESTIONS_FILE = settings.ROOT_DIR / "evaluation" / "test_questions.txt"
RESULTS_FILE = settings.ROOT_DIR / "evaluation" / "results.md"


def load_questions():
    known = set()                                  # all topic titles in our data
    for document in load_documents():
        known.add(document["title"])
    questions = []
    with open(QUESTIONS_FILE, encoding="utf-8-sig") as file:
        for line in file:
            if "|" not in line:
                continue
            question, titles = line.split("|")
            expected = []
            for title in titles.split(";"):
                if title.strip() in known:
                    expected.append(title.strip())
                else:
                    print("Title not in data:", title.strip())
            if expected:
                questions.append((question.strip(), expected))
    return questions


def find_rank(results, expected):
    titles = []                                    # unique topics in ranked order
    for result in results:
        if result["title"] not in titles:
            titles.append(result["title"])
    rank = 0
    for title in titles[:5]:
        rank += 1
        if title in expected:
            return rank
    return 0                                       # not in top 5


def evaluate(retriever, mode, questions):
    hit1 = 0
    hit3 = 0
    reciprocal = 0
    misses = []
    retriever.search("warm up", mode)              # do not time the first load
    start = time.time()
    for question, expected in questions:
        rank = find_rank(retriever.search(question, mode), expected)
        if rank == 1:
            hit1 += 1
        if 1 <= rank <= 3:
            hit3 += 1
        else:
            misses.append(question)
        if rank > 0:
            reciprocal += 1 / rank                 # higher rank = more points
    total = len(questions)
    seconds = (time.time() - start) / total
    row = f"| {100 * hit1 / total:.1f}% | {100 * hit3 / total:.1f}% | {reciprocal / total:.3f} | {seconds:.2f} |"
    return row, misses


def main():
    questions = load_questions()
    baseline = Retriever("baseline", use_reranker=False)
    improved = Retriever("improved")
    systems = [("1. Baseline (original settings)", baseline, "dense"),
               ("2. Better chunks + bge-small", improved, "dense"),
               ("3. + BM25 hybrid", improved, "hybrid"),
               ("4. + Reranker", improved, "rerank")]
    lines = [f"Test questions: {len(questions)}", "",
             "| System | Hit@1 | Hit@3 | MRR@5 | sec/question |", "|---|---|---|---|---|"]
    for name, retriever, mode in systems:
        row, misses = evaluate(retriever, mode, questions)
        lines.append(f"| {name} {row}")
        print(name, "- missed in top 3:", len(misses))
    print("Final system misses:", misses)
    RESULTS_FILE.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
