from pathlib import Path

from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pypdf import PdfReader

from answer import generate_answer
from chunker import chunk_pages
from search import index, search, load_saved

app = FastAPI(title="DocQA")
load_saved()

PAGE = Path(__file__).parent / "index.html"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(PAGE)


@app.post("/extract")
def extract(file: UploadFile):
    try:
        reader = PdfReader(file.file)
        pages = [{"page": n, "text": p.extract_text() or ""}
                 for n, p in enumerate(reader.pages, 1)]
    except Exception:
        raise HTTPException(400, "Could not read this PDF")
    chunks = chunk_pages(pages)
    if not chunks:
        raise HTTPException(400, "No text found in this PDF (is it a scan?)")
    index(chunks)
    return {"filename": file.filename, "chunks_indexed": len(chunks)}


@app.get("/search")
def find(question: str):
    return {"results": search(question)}


@app.get("/ask")
def ask(question: str):
    chunks = search(question)
    if not chunks:
        raise HTTPException(400, "Upload a PDF first")
    try:
        answer = generate_answer(question, chunks)
    except Exception as e:
        raise HTTPException(502, f"The AI service failed: {type(e).__name__}")
    return {"answer": answer, "sources": chunks}