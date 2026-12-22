# Central settings for the whole project
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent      # project root folder
RAW_DIR = ROOT_DIR / "data" / "raw"                    # downloaded files and PDFs
PROCESSED_DIR = ROOT_DIR / "data" / "processed"        # cleaned data
DOCUMENTS_FILE = PROCESSED_DIR / "documents.jsonl"     # one document per line

MEDLINEPLUS_PAGE = "https://medlineplus.gov/xml.html"  # page that lists data files
MEDLINEPLUS_BASE = "https://medlineplus.gov/xml/"      # folder that holds them

INDEX_DIR = ROOT_DIR / "storage"                        # where indexes are saved
PROFILES = {
    # settings of the original reference project
    "baseline": {"model": "sentence-transformers/all-MiniLM-L6-v2", "chunk_size": 500,
                 "overlap": 20, "add_title": False, "query_prefix": ""},
    # our improved settings
    "improved": {"model": "BAAI/bge-small-en-v1.5", "chunk_size": 900,
                 "overlap": 150, "add_title": True,
                 "query_prefix": "Represent this sentence for searching relevant passages: "},
}

ENV_FILE = ROOT_DIR / ".env"                      # secret key file (not in git)
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_MODEL = "gemini-3.5-flash-lite"            # online model
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:1.5b"                     # offline backup
TOP_CHUNKS = {"gemini": 5, "ollama": 3}           # context size per model
MIN_SCORE = -8.0                                  # lower score = off topic
