# Medical Information Assistant (RAG Chatbot)

A retrieval-augmented chatbot that answers health questions from trusted MedlinePlus content, cites its sources, and keeps working offline with a local model.

![App screenshot](assets/screenshot.png)

> For learning and demonstration only. It does not give a diagnosis.

## Highlights
- Improved retrieval Hit@3 from **73.7% to 94.7%** (Hit@1 from 36.8% to 68.4%) over a baseline, on 38 test questions
- Hybrid search (FAISS vectors + BM25 keywords) with cross-encoder reranking
- Online model (Gemini) with automatic fallback to a local model (Ollama)
- Cited answers, and an honest "I do not know" when nothing relevant is found
- Safety messages for crisis and emergency phrases

## How it works
```mermaid
flowchart LR
    A[MedlinePlus and PDFs] --> B[Clean and chunk]
    B --> C[(FAISS vectors)]
    B --> D[(BM25 keywords)]
    Q[Question] --> S{Safety check}
    S -- crisis --> H[Help message]
    S -- otherwise --> C
    S -- otherwise --> D
    C --> F[Rank fusion]
    D --> F
    F --> R[Reranker]
    R --> T{Relevant enough?}
    T -- no --> N[I do not know]
    T -- yes --> L[Gemini or Ollama]
    L --> O[Answer with sources]
```

## Evaluation
| System | Hit@1 | Hit@3 | MRR@5 | sec/question |
|---|---|---|---|---|
| Baseline: 500/20 chunks, MiniLM, vectors only | 36.8% | 73.7% | 0.548 | 0.01 |
| 900/150 chunks with titles, bge-small | 47.4% | 76.3% | 0.621 | 0.02 |
| + BM25 hybrid search | 55.3% | 86.8% | 0.709 | 0.03 |
| + Cross-encoder reranker | **68.4%** | **94.7%** | **0.808** | 1.76 |

The test questions were AI-generated. The scores measure whether the right topic is retrieved, not the quality of the written answer. Timings are from a laptop CPU (i7-8650U, 8 GB RAM).

## Tech stack
| Part | Choice |
|---|---|
| Interface | Streamlit |
| Embeddings | BAAI/bge-small-en-v1.5 |
| Search | FAISS, rank-bm25, Reciprocal Rank Fusion |
| Reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| Language models | Gemini 3.5 Flash-Lite, qwen2.5:1.5b (Ollama) |
| Text splitting | LangChain text splitters |

## Design decisions
- Plain Python for the pipeline, so every step is visible and easy to debug
- Small local model for an 8 GB laptop: qwen2.5:1.5b ran at 14.2 tokens/s, llama3.2:3b at 6.1
- A score threshold stops off-topic questions before any language model is called

## Quick start (Windows PowerShell)
Requires Python 3.12, Git and [Ollama](https://ollama.com). A Gemini API key is optional: without it the offline model answers.

```powershell
git clone https://github.com/Sanaullahkhan10/medical-rag-chatbot.git
cd medical-rag-chatbot
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_env.ps1
.\scripts\set_key.ps1
.\.venv\Scripts\python.exe -m src.ingestion.download
.\.venv\Scripts\python.exe -m src.ingestion.load_documents
.\.venv\Scripts\python.exe -m src.retrieval.build_index
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Optional: put your own PDF files in `data\raw` before loading documents.

Run the evaluation: `.\.venv\Scripts\python.exe -m evaluation.evaluate`

## Project structure
```
app.py             Web interface
config/            Settings
src/ingestion/     Download, clean and chunk data
src/retrieval/     Embeddings, indexes, hybrid search, reranker
src/generation/    Prompt, models, chatbot logic
evaluation/        Test questions and results
scripts/           Setup and API key
```

## Privacy
In online mode the question and retrieved text are sent to the Google Gemini API. In offline mode they stay on your computer. The API key is kept in a local `.env` file that is not in this repository.

## Limitations and next steps
- Crisis, emergency and follow-up detection use fixed word lists
- The small offline model can miss citations or add unsupported details
- English only
- Next: human-written test set, answer quality evaluation, Urdu support

## Acknowledgements
- Health information from [MedlinePlus.gov](https://medlineplus.gov), US National Library of Medicine. The data is downloaded by the scripts and is not stored here.
- Inspired by the entbappy medical chatbot; the code was rewritten and extended.

## Author
Sanaullah Khan - [GitHub](https://github.com/Sanaullahkhan10)

## License
MIT
