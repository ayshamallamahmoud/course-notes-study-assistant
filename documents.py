from pathlib import Path

from pypdf import PdfReader


def read_page(pdf_path: Path, page_number: int) -> str:
    reader = PdfReader(pdf_path)

    if not 1 <= page_number <= len(reader.pages):
        raise ValueError(f"Choose a page between 1 and {len(reader.pages)}.")

    # PDF viewers count from 1. Python indexes count from 0.
    return reader.pages[page_number - 1].extract_text() or ""

def get_pages(document_id: str, pages: list[int]) -> list[dict]:
    notes_folder = Path(__file__).parent / "notes"
    documents = {path.stem: path for path in notes_folder.glob("*.pdf")}

    if document_id not in documents:
        raise ValueError(f"Unknown document: {document_id}")
    if not pages:
        raise ValueError("Choose at least one page.")

    pdf_path = documents[document_id]
    reader = PdfReader(pdf_path)
    results = []

    for page_number in pages:
        if not 1 <= page_number <= len(reader.pages):
            raise ValueError(f"{pdf_path.name} has pages 1 to {len(reader.pages)}.")

        results.append({
            "document_id": document_id,
            "filename": pdf_path.name,
            "page": page_number,
            "text": reader.pages[page_number - 1].extract_text() or "",
        })

    return results

if __name__ == "__main__":
    notes_folder = Path(__file__).parent / "notes"
    filename = input("PDF filename (including .pdf): ").strip()
    page_number = int(input("Page number: "))

    text = read_page(notes_folder / filename, page_number)
    print(f"\n{filename} | page {page_number}\n")
    print(text if text.strip() else "No selectable text found on this page.")