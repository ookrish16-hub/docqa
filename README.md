# DocQA: Ask questions about a PDF and get answers with page citations

A FastAPI app that reads a PDF, finds the passages relevant to your question using hybrid search (meaning + keywords), and asks an LLM to answer using only those passages, citing page numbers.

**Status:** work in progress. Core pipeline and search evaluation are done. See the [roadmap](#roadmap).

## Architecture

```mermaid
flowchart LR
    subgraph Indexing["POST /extract"]
        A[PDF upload] --> B[pypdf: text per page]
        B --> C[chunker: 800 chars, 150 overlap, keeps page number]
        C --> D[Embeddings: all-MiniLM-L6-v2]
        C --> E[Keyword index: BM25]
    end

    subgraph Asking["GET /ask"]
        Q[Question] --> F[Vector ranking]
        Q --> G[BM25 ranking]
        F --> H[Reciprocal rank fusion]
        G --> H
        H --> I[Top 3 chunks with page numbers]
        I --> J[Gemini: answer using only this context]
        J --> K[Answer with page citations + sources]
    end

    D -.-> F
    E -.-> G
```

| File | Role |
|---|---|
| `main.py` | FastAPI endpoints: `/extract`, `/search`, `/ask` |
| `chunker.py` | Splits page text into overlapping chunks, keeping page numbers |
| `search.py` | Builds the indexes and runs vector, keyword or hybrid search |
| `answer.py` | Builds the prompt and calls Gemini |
| `eval.py` | Measures search accuracy on a question set |

## How search is evaluated

`eval.py` runs 20 questions against a 51-page PDF and checks whether the correct page is in the top 3 results. Ten questions reuse words from the page, and ten are paraphrased.

| Method | Correct page in top 3 |
|---|---|
| Vector search only | 17/20 |
| Keyword search (BM25) only | 19/20 |
| Hybrid (default) | 19/20 |

Notes:
- 20 questions is a small test set, so a one or two question gap is weak evidence.
- The remaining failure needs outside knowledge (the question calls Punxsutawney Phil a "groundhog", but the page never uses that word).
- The test PDF is not included in this repo. To reproduce, supply your own PDF, edit `TESTS` in `eval.py` with questions and page numbers, then run `python eval.py yourfile.pdf`.

## Run it locally

Requires Python 3.10+ and a free [Gemini API key](https://aistudio.google.com/app/apikey).

```powershell
git clone https://github.com/ookrish16-hub/docqa.git
cd docqa
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY="your-key"
python -m uvicorn main:app --reload
```

On macOS or Linux, activate with `source .venv/bin/activate` and set the key with `export GEMINI_API_KEY="your-key"`.

Open http://127.0.0.1:8000/docs, then:

1. `POST /extract`: upload a PDF.
2. `GET /search?question=...`: see the matching chunks.
3. `GET /ask?question=...`: get an answer with page citations.

The first run downloads the embedding model, so it is slow.

## Limitations

- The index is held in memory, so you must re-upload the PDF after a restart.
- Only one document at a time.
- Scanned PDFs (images with no text layer) are not supported, because there is no OCR.
- Parts of the uploaded PDF are sent to Google's Gemini API, so don't upload private documents.

## Roadmap

- [ ] Persist the index in a database
- [ ] Support multiple documents
- [ ] Run `eval.py` automatically with GitHub Actions
- [ ] Add a reranker and measure whether it helps
- [ ] Dockerfile and a hosted demo