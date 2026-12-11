from functools import lru_cache
from pathlib import Path

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from documents import get_pages


@lru_cache(maxsize=1)
def build_index():
    notes_folder = Path(__file__).parent / "notes"
    pages = []

    for pdf_path in sorted(notes_folder.glob("*.pdf")):
        page_count = len(PdfReader(pdf_path).pages)
        records = get_pages(pdf_path.stem, list(range(1, page_count + 1)))
        pages.extend(record for record in records if record["text"].strip())

    if not pages:
        raise ValueError("No readable PDF pages found in the notes folder.")

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    page_vectors = vectorizer.fit_transform(page["text"] for page in pages)
    return pages, vectorizer, page_vectors


def find_topic(topic: str) -> list[dict]:
    if not topic.strip():
        raise ValueError("Enter a topic to search for.")

    pages, vectorizer, page_vectors = build_index()
    query_vector = vectorizer.transform([topic])
    scores = cosine_similarity(query_vector, page_vectors)[0]

    matches = []
    for index in scores.argsort()[::-1][:3]:
        if scores[index] <= 0:
            break

        page = pages[index]
        text = " ".join(page["text"].split())
        preview = text if len(text) <= 200 else text[:201].rsplit(" ", 1)[0] + "…"
        matches.append({
            "document_id": page["document_id"],
            "filename": page["filename"],
            "page": page["page"],
            "preview": preview
        })

    return matches


if __name__ == "__main__":
    topic = input("Enter a topic: ")
    results = find_topic(topic)

    if not results:
        print("No matching pages found.")

    for result in results:
        print(f"{result['filename']} | page {result['page']}")
        print(result["preview"])
        print()