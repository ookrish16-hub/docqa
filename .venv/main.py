from fastapi import FastAPI, UploadFile, HTTPException
from pypdf import PdfReader

app = FastAPI()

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
    return {"filename": file.filename, "pages": pages}
