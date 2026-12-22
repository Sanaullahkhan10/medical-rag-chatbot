# Try a question from the terminal and show the top 3 topics
import sys

from config import settings
from src.retrieval.embeddings import embed, load_model
from src.retrieval.vector_store import load_index, search


def main():
    question = " ".join(sys.argv[1:])
    for profile in settings.PROFILES:
        options = settings.PROFILES[profile]
        model = load_model(options["model"])
        index, chunks = load_index(profile)
        query_vector = embed(model, [options["query_prefix"] + question])
        print(f"--- {profile} ---")
        for result in search(index, chunks, query_vector, 3):
            print(f"{result['score']:.2f}  {result['title']}")


if __name__ == "__main__":
    main()
