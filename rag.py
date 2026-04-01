import os
from PyPDF2 import PdfReader
import docx
import streamlit as st

DATA_FOLDER = "data"

@st.cache_resource
def load_documents():
    docs = []

    for file in os.listdir(DATA_FOLDER):
        path = os.path.join(DATA_FOLDER, file)

        if file.endswith(".pdf"):
            reader = PdfReader(path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            docs.append((text.strip(), file))

        elif file.endswith(".txt"):
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            docs.append((text, file))

        elif file.endswith(".docx"):
            doc = docx.Document(path)
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            docs.append((text.strip(), file))

    return docs


def _get_doc_categories(source: str) -> set:
    source_lower = source.lower()
    categories = set()
    if "insurance" in source_lower or "crop_insurance" in source_lower:
        categories.add("insurance")
        categories.add("scheme")
    if "pm_kisan" in source_lower or "pm kisan" in source_lower or "kisan" in source_lower:
        categories.add("pmkisan")
        categories.add("scheme")
    if "soil" in source_lower:
        categories.add("soil")
    if "disease" in source_lower or "pest" in source_lower:
        categories.add("disease")
    if "scheme" in source_lower or "schemes" in source_lower:
        categories.add("scheme")
    return categories


def search_docs(query, docs):
    """
    Search documents and return the best matching document(s) with source list.

    Returns:
      (combined_text, [source1, source2, ...])
    """
    query_lower = (query or "").lower().strip()
    if not query_lower:
        return "", []

    scheme_keywords = ["scheme", "yojana", "subsidy", "insurance", "kisan", "pm kisan", "pm-kisan", "pmkisan"]
    scheme_specific_phrases = ["pm kisan", "pm-kisan", "pradhan mantri kisan yojana", "pradhan mantri kisan", "pmfby"]
    disease_keywords = ["disease", "pest", "infection", "blight", "rust", "wilt", "fungus", "fungal", "aphid"]
    soil_keywords = ["soil", "soil health", "fertility", "ph", "nutrient"]

    query_tokens = [tok for tok in query_lower.replace('-', ' ').split() if len(tok) > 2]

    query_has_scheme = any(k in query_lower for k in scheme_keywords)
    query_has_scheme_specific = any(phrase in query_lower for phrase in scheme_specific_phrases)
    query_has_disease = any(k in query_lower for k in disease_keywords)
    query_has_soil = any(k in query_lower for k in soil_keywords)
    query_has_pmkisan = any(phrase in query_lower for phrase in ["pm kisan", "pm-kisan", "pradhan mantri kisan", "pmkisan"])

    scored_docs = []

    for text, source in docs:
        text_lower = (text or "").lower()
        categories = _get_doc_categories(source)
        score = 0

        if query_lower in text_lower and query_lower:
            score += 120

        if any(phrase in query_lower for phrase in scheme_specific_phrases) and any(phrase in text_lower for phrase in scheme_specific_phrases):
            score += 100

        if any(phrase in query_lower for phrase in soil_keywords) and "soil" in categories:
            score += 90
        if any(phrase in query_lower for phrase in ["insurance", "crop insurance"]) and "insurance" in categories:
            score += 90
        if any(phrase in query_lower for phrase in ["pm kisan", "pm-kisan", "pradhan mantri kisan"]) and "pmkisan" in categories:
            score += 90

        if any(k in query_lower for k in scheme_keywords) and any(k in text_lower for k in scheme_keywords):
            score += 50
        if any(k in query_lower for k in disease_keywords) and any(k in text_lower for k in disease_keywords):
            score += 50
        if any(k in query_lower for k in soil_keywords) and any(k in text_lower for k in soil_keywords):
            score += 50

        token_match_count = sum(
            1
            for token in query_tokens
            if token in text_lower and token not in ['how', 'what', 'who', 'where', 'when', 'why']
        )
        score += token_match_count * 8

        if score > 0:
            scored_docs.append((score, source, text, categories))

    if not scored_docs:
        return "", []

    available_categories = set()
    for _, _, _, cats in scored_docs:
        available_categories.update(cats)

    if query_has_scheme and "scheme" not in available_categories:
        return "", []
    if query_has_pmkisan and "pmkisan" not in available_categories:
        return "", []
    if query_has_soil and "soil" not in available_categories:
        return "", []
    if query_has_disease and "disease" not in available_categories:
        return "", []

    scored_docs.sort(reverse=True, key=lambda x: x[0])
    top_score = scored_docs[0][0]

    if top_score < 35:
        return "", []

    selected = [item for item in scored_docs if item[0] >= max(35, top_score * 0.5)]

    selected_sources = []
    selected_texts = []
    for _, source, text, _ in selected[:3]:
        if source not in selected_sources:
            selected_sources.append(source)
            selected_texts.append(text)

    combined_text = "\n\n".join(selected_texts)
    return combined_text, selected_sources