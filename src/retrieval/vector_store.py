# Saves, loads and searches the FAISS vector index
import json

import faiss

from config import settings


def save_index(profile, vectors, chunks):
    folder = settings.INDEX_DIR / profile
    folder.mkdir(parents=True, exist_ok=True)
    index = faiss.IndexFlatIP(vectors.shape[1])        # exact cosine search
    index.add(vectors)
    faiss.write_index(index, str(folder / "index.faiss"))
    (folder / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")


def load_index(profile):
    folder = settings.INDEX_DIR / profile
    index = faiss.read_index(str(folder / "index.faiss"))
    chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
    return index, chunks


def search(index, chunks, query_vector, top_k):
    scores, positions = index.search(query_vector, top_k)   # nearest vectors
    results = []
    for i in range(len(positions[0])):
        chunk = dict(chunks[positions[0][i]])          # copy the matching chunk
        chunk["score"] = float(scores[0][i])           # higher = more similar
        results.append(chunk)
    return results
