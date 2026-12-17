def chunk_pages(pages, size=800, overlap=150):
    chunks = []
    for page in pages:
        text = " ".join(page["text"].split())
        start = 0
        while start < len(text):
            chunks.append({
                "page": page["page"],
                "text": text[start:start + size],
            })
            if start + size >= len(text):
                break
            start += size - overlap
    return chunks