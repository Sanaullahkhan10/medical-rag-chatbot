# Builds one search index for every profile (old index is replaced)
import time

from config import settings
from src.ingestion.chunking import load_documents, make_chunks
from src.retrieval.embeddings import embed, load_model
from src.retrieval.vector_store import save_index


def main():
    documents = load_documents()
    for profile in settings.PROFILES:
        options = settings.PROFILES[profile]
        chunks = make_chunks(documents, options["chunk_size"], options["overlap"], options["add_title"])
        texts = []
        for chunk in chunks:
            texts.append(chunk["search_text"])
        model = load_model(options["model"])
        start = time.time()
        vectors = embed(model, texts, show_progress=True)
        save_index(profile, vectors, chunks)
        print(f"{profile}: {len(chunks)} chunks in {time.time() - start:.0f} sec")


if __name__ == "__main__":
    main()
