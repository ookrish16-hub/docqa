from fastapi import FastAPI, UploadFile, HTTPException
from pypdf import PdfReader
from chunker import chunk_pages
from search import index, search, load_saved

app = FastAPI()
load_saved()

@app.post("/extract")
def extract(file: UploadFile):
    try:
        reader = PdfReader(file.file)
        pages = [
            {"page": n, "text": p.extract_text() or ""}
            for n, p in enumerate(reader.pages, 1)
        ]
    except Exception:
        raise HTTPException(400, "Could not read this PDF")
    chunks = chunk_pages(pages)
    if not chunks:
        raise HTTPException(400, "No text found in this PDF")
    index(chunks)
    return {"filename": file.filename, "chunks_indexed": len(chunks)}

@app.get("/search")
def find(question: str):
    return {"results": search(question)}
from answer import generate_answer

@app.get("/ask")
def ask(question: str):
    chunks = search(question)
    if not chunks:
        raise HTTPException(400, "Upload a PDF first")
    return {"answer": generate_answer(question, chunks), "sources": chunks}

from answer import generate_answer

@app.get("/ask")
def ask(question: str):
    chunks = search(question)
    if not chunks:
        raise HTTPException(400, "Upload a PDF first")
    return {"answer": generate_answer(question, chunks), "sources": chunks}

from answer import generate_answer

@app.get("/ask")
def ask(question: str):
    chunks = search(question)
    if not chunks:
        raise HTTPException(400, "Upload a PDF first")
    return {"answer": generate_answer(question, chunks), "sources": chunks}
