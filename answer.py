from google import genai

client = genai.Client()

def generate_answer(question, chunks):
    context = "\n\n".join(f"[page {c['page']}] {c['text']}" for c in chunks)
    prompt = (
        "Answer using only the context below. Cite pages like [page 2]. "
        "If the answer is not there, say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    response = client.models.generate_content(
        model="gemini-3.8-flash", contents=prompt
    )
    return response.text
