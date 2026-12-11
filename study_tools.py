from documents import get_pages

# Member 4 model.py dosyasını hazırladığında buradaki importu onun fonksiyon adına göre güncelleyeceğiz.
try:
    from model import generate_response as call_model
except ImportError:
    call_model = None


def summarize_notes(document_id: str, pages: list[int]) -> str:
    """Summarize up to 3 selected pages from a lecture PDF."""
    if not pages:
        return "Error: Please provide at least one page number to summarize."

    if len(pages) > 3:
        return "Error: You can summarize a maximum of 3 pages per request. Please select fewer pages."

    try:
        records = get_pages(document_id, pages)
    except ValueError as e:
        return f"Error: {str(e)}"

    valid_records = [r for r in records if len(r["text"].strip()) >= 40]
    if not valid_records:
        return (
            f"Insufficient content on the selected pages ({pages}) of '{document_id}'. "
            "The pages may be empty or contain only a title/headings."
        )

    filename = valid_records[0]["filename"]
    formatted_sections = [
        f"--- {r['filename']} (Page {r['page']}) ---\n{r['text'].strip()}"
        for r in valid_records
    ]
    combined_text = "\n\n".join(formatted_sections)
    page_list_str = ", ".join(str(r["page"]) for r in valid_records)

    prompt = (
        "You are a helpful study assistant. Summarize the lecture notes provided below.\n"
        "Rules:\n"
        "1. Write 3 to 5 concise bullet points covering only the main ideas.\n"
        "2. Use ONLY the provided text; do not add outside knowledge.\n"
        f"3. Cite the source filename ({filename}) and page numbers ({page_list_str}) clearly.\n\n"
        f"LECTURE NOTES:\n{combined_text}"
    )

    if call_model is None:
        return (
            f"[Pending model.py integration] Ready to summarize {filename} (Pages: {page_list_str}).\n"
            f"Extracted character count: {len(combined_text)}"
        )

    return call_model(prompt)


def create_quiz(document_id: str, pages: list[int]) -> str:
    """Generate 3 practice questions and an answer key from selected pages (Member 3)."""
    return "create_quiz is currently under development by Member 3."