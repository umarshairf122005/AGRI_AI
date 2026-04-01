from config import model
from utils.rag import load_documents, search_docs
from googletrans import Translator

documents = load_documents()
translator = Translator()

def get_response(prompt, image=None, lang="en"):
    prompt_lower = (prompt or "").lower().strip()

    context, sources = search_docs(prompt, documents)
    has_rag = bool(sources)
    source_text = f"\n\nReferenced PDFs: {', '.join(sources)}" if has_rag else ""
    scheme_used = sources[0] if sources else None

    scheme_keywords = ["scheme", "yojana", "pm kisan", "subsidy", "insurance", "kisan"]
    disease_keywords = ["disease", "pest", "infection", "blight", "rust", "wilt"]

    if has_rag:
        # Document-based RAG flow (only when search_docs finds relevant PDF matches)
        if any(k in prompt_lower for k in scheme_keywords):
            response_format = "Give a short, simple summary of the scheme or policy described in the provided context. "
            question_context = ""
        else:
            response_format = "Identify the disease or pest issue from the evidence, then provide a practical diagnosis and step-by-step solution. Include prevention tips."
            question_context = "Use image and text details if available to name the disease/pest and recommend treatment."

        fallback_note = ""
        final_prompt = f"""
You are an agriculture expert helping farmers.

Use only the following extracted information from the PDFs:
{context}

{question_context}

{response_format}

Answer in {lang} language, in simple easy words and short sentences.

Question: {prompt}
"""
    else:
        # Non-RAG general knowledge flow
        source_text = ""
        fallback_note = ""
        final_prompt = f"""
You are an agriculture expert helping farmers.

Give a helpful answer based on general agricultural knowledge.

Answer in {lang} language, in simple easy words and short sentences.

Question: {prompt}
"""

    try:
        if image:
            if isinstance(image, list):
                response = model.generate_content([final_prompt] + image)
            else:
                response = model.generate_content([final_prompt, image])
        else:
            response = model.generate_content(final_prompt)

        text = response.text.strip()

        if has_rag and scheme_used:
            text += f"\n\n(Specific scheme reference: {scheme_used})"

    except Exception as e:
        # Handle quota/timeout/network errors gracefully
        err_msg = str(e)
        if "ResourceExhausted" in err_msg or "quota" in err_msg.lower() or "rate limit" in err_msg.lower():
            fallback = "\n\n⚠️ API quota/rate limit reached. Showing best available data from local documents."
        else:
            fallback = f"\n\n⚠️ Model request failed: {err_msg}. Showing best available data from local documents."

        # If we have RAG context, use it directly
        if context.strip():
            text = f"{context.strip()}\n\n[Note: model call failed; output is from local RAG context only]{fallback}"
            if has_rag and scheme_used:
                text += f"\n\n(Specific scheme reference: {scheme_used})"
        else:
            text = f"Sorry, the AI service is unavailable right now. Please try again later.{fallback}"

    # Translate if requested non-English and not already handled by model's output.
    if lang != "en":
        translate_to = {
            "doi": "hi",
            "brx": "hi",
            "mni": "hi",
            "ks": "hi",
            "sd": "ur",
            "sat": "hi",
            "or": "hi",
            "as": "hi",
            "sa": "hi"
        }.get(lang, lang)

        try:
            translated = translator.translate(text, dest=translate_to)
            text = translated.text
        except Exception as e:
            text += f"\n\n(Translation error for {lang}: {str(e)})"

    return text + source_text + fallback_note