# Turns text into number vectors (embeddings)
from sentence_transformers import SentenceTransformer


def load_model(name):
    try:
        return SentenceTransformer(name, local_files_only=True)  # works offline
    except Exception:
        return SentenceTransformer(name)                         # first time: download


def embed(model, texts, show_progress=False):
    vectors = model.encode(texts, batch_size=32, normalize_embeddings=True,
                           show_progress_bar=show_progress)
    return vectors.astype("float32")                             # FAISS needs float32
