# Turns raw files (MedlinePlus XML and PDFs) into clean documents
import json
import re
import xml.etree.ElementTree as ET
from html import unescape

from pypdf import PdfReader

from config import settings


def tidy_spaces(text):
    text = re.sub(r"[ \t]+", " ", text)          # many spaces become one
    text = re.sub(r" ?\n ?", "\n", text)         # no spaces around new lines
    text = re.sub(r"\n{3,}", "\n\n", text)       # no big empty gaps
    text = re.sub(r" +([.,;:?!])", r"\1", text)  # no space before punctuation
    return text.strip()


def clean_html(html):
    text = re.sub(r"</(p|h\d|ul|ol)>", "\n\n", html)   # end of block = new paragraph
    text = re.sub(r"<li[^>]*>", "\n- ", text)          # list item = dash
    text = re.sub(r"<[^>]+>", " ", text)               # remove other HTML tags
    return tidy_spaces(unescape(text))                 # decode symbols like &amp;


def load_medlineplus():
    documents = []
    xml_files = sorted(settings.RAW_DIR.glob("mplus_topics_*.xml"))
    if not xml_files:
        return documents
    root = ET.parse(xml_files[-1]).getroot()           # read the newest file
    for topic in root.findall("health-topic"):
        if topic.get("language") != "English":         # skip Spanish topics
            continue
        text = clean_html(topic.findtext("full-summary", default=""))
        if not text:
            continue
        synonyms = []                                  # other names of the topic
        for item in topic.findall("also-called"):
            synonyms.append(item.text)
        documents.append({"title": topic.get("title"), "url": topic.get("url"),
                          "source": "MedlinePlus", "synonyms": synonyms, "text": text})
    return documents


def load_pdfs():
    documents = []
    for path in sorted(settings.RAW_DIR.glob("*.pdf")):
        number = 0
        for page in PdfReader(path).pages:             # one document per page
            number += 1
            text = tidy_spaces(page.extract_text() or "")
            if text:
                documents.append({"title": f"{path.stem} - page {number}", "url": "",
                                  "source": path.name, "synonyms": [], "text": text})
    return documents


def main():
    documents = load_medlineplus() + load_pdfs()
    if not documents:
        raise RuntimeError("No documents found in data/raw")
    settings.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    total_words = 0
    with open(settings.DOCUMENTS_FILE, "w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document) + "\n")    # save one per line
            total_words += len(document["text"].split())
    print("Documents:", len(documents))
    print("Total words:", total_words)
    print("Sample:", documents[0]["title"])
    print(documents[0]["text"][:300])


if __name__ == "__main__":
    main()

