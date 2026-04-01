import os
from typing import List, Tuple

import faiss
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer

try:
    import openai
except ImportError:
    openai = None


DATA_FOLDER = "data"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # sentence-transformers small model
RAG_CHUNK_MIN_WORDS = 200
RAG_CHUNK_MAX_WORDS = 500


def load_pdf_texts(folder_path: str = DATA_FOLDER) -> List[Tuple[str, str]]:
    """Load text from PDF and TXT files under a folder."""
    texts = []
    for filename in os.listdir(folder_path):
        path = os.path.join(folder_path, filename)
        if filename.lower().endswith(".pdf"):
            reader = PdfReader(path)
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            texts.append((text.strip(), filename))
        elif filename.lower().endswith(".txt"):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                texts.append((f.read().strip(), filename))
    return texts


def chunk_text(text: str, min_size: int = RAG_CHUNK_MIN_WORDS, max_size: int = RAG_CHUNK_MAX_WORDS) -> List[str]:
    """Split a text into chunks near the target word size, with overlap."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        end = min(i + max_size, len(words))
        chunk = " ".join(words[i:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end == len(words):
            break
        i += min_size
    return chunks


def build_corpus_chunks(source_texts: List[Tuple[str, str]]) -> Tuple[List[str], List[str]]:
    """Return list of chunks and parallel list of chunk source ids."""
    chunk_texts, chunk_sources = [], []
    for text, source in source_texts:
        for chunk in chunk_text(text):
            chunk_texts.append(chunk)
            chunk_sources.append(source)
    return chunk_texts, chunk_sources


def embed_texts(texts: List[str], model_name: str = EMBEDDING_MODEL):
    """Embed a list of texts using sentence-transformers."""
    model = SentenceTransformer(model_name)
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embeddings


def build_faiss_index(embeddings) -> faiss.IndexFlatIP:
    """Build a FAISS index (cosine via normalized vectors) and return it."""
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    return index


def retrieve_relevant_chunks(
    query: str,
    index: faiss.IndexFlatIP,
    chunk_texts: List[str],
    chunk_sources: List[str],
    emb_model: SentenceTransformer,
    top_k: int = 3,
) -> List[Tuple[str, str, float]]:
    """Retrieve top-k chunk text/source pairs for a user query."""
    query_emb = emb_model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_emb)
    scores, indices = index.search(query_emb, top_k)
    results = []
    for idx, score in zip(indices[0], scores[0]):
        if idx < 0 or idx >= len(chunk_texts):
            continue
        results.append((chunk_texts[idx], chunk_sources[idx], float(score)))
    return results


def build_prompt(retrieved_chunks: List[Tuple[str, str, float]], query: str) -> str:
    """Build a context-grounded RAG prompt for an LLM."""
    context = "\n\n".join(f"[{src}] {text}" for text, src, _ in retrieved_chunks)
    return (
        "Context:\n"
        f"{context}\n\n"
        "Question:\n"
        f"{query}\n\n"
        "Instructions:\n"
        "- Answer using ONLY the provided context\n"
        "- Keep the answer to 2-3 lines (approx 40-60 words)\n"
        "- Use simple and clear language\n"
        "- Do not add extra information outside the context\n"
        "- If answer is not found, say \"No relevant information found\"\n"
    )


def generate_answer_gemini(prompt: str) -> str:
    """Generate answer from an LLM. Uses OpenAI-compatible API as a fallback."""
    if openai is None:
        raise RuntimeError("openai package is not installed. `pip install openai` to use this function.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("OPENAI_API_KEY is required in environment")

    openai.api_key = api_key

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a concise assistant that answers based only on context."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=220,
        temperature=0.2,
        top_p=1.0,
        n=1,
    )

    text = response.choices[0].message.content.strip()
    return text


def run_rag_loop():
    data = load_pdf_texts(DATA_FOLDER)
    if not data:
        raise FileNotFoundError(f"No supported files found in {DATA_FOLDER}")

    chunks, sources = build_corpus_chunks(data)
    if not chunks:
        raise ValueError("No chunks were created. Check input documents")

    emb_model = SentenceTransformer(EMBEDDING_MODEL)
    embeddings = embed_texts(chunks, EMBEDDING_MODEL)
    index = build_faiss_index(embeddings)

    print("RAG system ready. Type a query, or 'exit' to stop.")
    while True:
        query = input("Query: ").strip()
        if query.lower() in ["exit", "quit"]:
            print("Bye")
            break
        retrieved = retrieve_relevant_chunks(query, index, chunks, sources, emb_model, top_k=3)
        if not retrieved:
            print("No relevant information found")
            continue
        prompt = build_prompt(retrieved, query)
        try:
            answer = generate_answer_gemini(prompt)
        except Exception as e:
            print("LLM generation failed:", e)
            print("Prompt used (for local testing):")
            print(prompt)
            continue

        source_refs = list(dict.fromkeys(chunk_source for _, chunk_source, _ in retrieved))
        lines = [ln.strip() for ln in answer.strip().splitlines() if ln.strip()]
        short_answer = "\n".join(lines[:3]) if lines else "No relevant information found"

        print("\n=== Answer (2-3 lines) ===")
        print(short_answer)
        print("---")
        print("Source references:", ", ".join(source_refs))
        print("=== End ===\n")


if __name__ == "__main__":
    run_rag_loop()
