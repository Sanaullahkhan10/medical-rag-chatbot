# Splits documents into small overlapping pieces
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import settings


def load_documents():
    documents = []
    with open(settings.DOCUMENTS_FILE, encoding="utf-8") as file:
        for line in file:                                  # one document per line
            documents.append(json.loads(line))
    return documents


def make_chunks(documents, chunk_size, overlap, add_title):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
    chunks = []
    for document in documents:
        for piece in splitter.split_text(document["text"]):
            search_text = piece                            # text used for searching
            if add_title:
                heading = document["title"]
                if document["synonyms"]:
                    heading += " (also called: " + ", ".join(document["synonyms"]) + ")"
                search_text = heading + "\n" + piece
            chunks.append({"title": document["title"], "url": document["url"],
                           "source": document["source"], "text": piece,
                           "search_text": search_text})
    return chunks
