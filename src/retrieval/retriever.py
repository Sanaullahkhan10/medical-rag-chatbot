# Finds the best chunks: vector search, keyword search and reranking
import re

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from config import settings
from src.retrieval.embeddings import embed, load_model
from src.retrieval.vector_store import load_index

RERANKER_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
# very common words that do not help keyword search
STOP_WORDS = {"a", "an", "the", "is", "are", "am", "i", "my", "me", "it", "in", "on", "of",
              "to", "and", "or", "with", "for", "what", "why", "how", "do", "does", "that"}


def tokenize(text):
    words = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):   # split into words
        if word not in STOP_WORDS:
            words.append(word)
    return words


def load_reranker():
    try:
        return CrossEncoder(RERANKER_NAME, local_files_only=True)   # offline
    except Exception:
        return CrossEncoder(RERANKER_NAME)                          # first download


def get_score(result):
    return result["score"]


class Retriever:
    def __init__(self, profile="improved", use_reranker=True):
        self.options = settings.PROFILES[profile]
        self.model = load_model(self.options["model"])       # embedding model
        self.index, self.chunks = load_index(profile)        # saved FAISS index
        all_words = []
        for chunk in self.chunks:
            all_words.append(tokenize(chunk["search_text"]))
        self.bm25 = BM25Okapi(all_words)                     # keyword index
        self.reranker = None
        if use_reranker:
            self.reranker = load_reranker()

    def dense(self, question, top_k):
        # search by meaning, returns chunk positions
        vector = embed(self.model, [self.options["query_prefix"] + question])
        return self.index.search(vector, top_k)[1][0].tolist()

    def keyword(self, question, top_k):
        # search by matching words
        scores = self.bm25.get_scores(tokenize(question))
        positions = []
        for position in scores.argsort()[::-1][:top_k]:      # highest first
            if scores[position] > 0:
                positions.append(int(position))
        return positions

    def hybrid(self, question, top_k):
        # rank fusion: a chunk high in either list earns more points
        points = {}
        for positions in [self.dense(question, top_k), self.keyword(question, top_k)]:
            rank = 0
            for position in positions:
                rank += 1
                points[position] = points.get(position, 0) + 1 / (60 + rank)
        return sorted(points, key=points.get, reverse=True)[:top_k]

    def search(self, question, mode="rerank", top_k=30):
        if mode == "dense":
            positions = self.dense(question, top_k)
        else:
            positions = self.hybrid(question, top_k)
        results = []
        for position in positions:
            results.append(dict(self.chunks[position]))      # copy chunk
        if mode == "rerank":
            pairs = []
            for result in results:
                pairs.append([question, result["search_text"]])
            scores = self.reranker.predict(pairs)            # read question + text
            for i in range(len(results)):
                results[i]["score"] = float(scores[i])
            results.sort(key=get_score, reverse=True)
        return results
