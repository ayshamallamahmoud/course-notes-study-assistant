from documents import get_pages
from model import call_llm  # Member 4'ün model.py içindeki fonksiyon adına göre güncellenebilir


def summarize_notes(document_id: str, pages: list[int]) -> str:
    """
    Seçilen PDF belgesinin belirtilen sayfalarından 3-5 maddelik kısa özet çıkarır.
    """
    if not document_id or not isinstance(document_id, str):
        return "Error: A valid document_id must be provided."

    if not pages or not isinstance(pages, list):
        return "Error: Please provide a non-empty list of page numbers."

    if len(pages) > 3:
        return "Error: You can summarize a maximum of 3 pages per request."

    # Member 1'in yazdığı get_pages fonksiyonunu çağır
    try:
        page_records = get_pages(document_id, pages)
    except Exception as e:
        return f"Error retrieving pages: {str(e)}"

    if not page_records:
        return f"Error: No content found for document '{document_id}' on pages {pages}."

    # Sayfa metinlerini ve kaynak etiketlerini birleştir
    combined_sections = []
    filename = f"{document_id}.pdf"

    for record in page_records:
        if isinstance(record, dict):
            filename = record.get("filename", filename)
            page_num = record.get("page", "?")
            text = record.get("text", "").strip()
        else:
            # Eğer get_pages doğrudan string dönüyorsa yedek kontrol
            page_num = pages[0] if len(pages) == 1 else str(pages)
            text = str(record).strip()

        if text:
            combined_sections.append(f"\n{text}")

    full_text = "\n\n".join(combined_sections).strip()

    # Başlık slaytı veya boş sayfa kontrolü (uydurmayı önlemek için)
    if len(full_text) < 50:
        return (
            f"Insufficient content on {filename} (pages {pages}) to generate a meaningful summary."
        )

    prompt = (
        "You are a helpful academic study assistant. Summarize the following lecture notes "
        "in 3 to 5 concise bullet points. Use ONLY the provided text; do not add outside facts.\n\n"
        f"{full_text}"
    )

    try:
        summary = call_llm(prompt)
    except Exception as e:
        return f"Error generating summary from model: {str(e)}"

    page_list_str = ", ".join(str(p) for p in pages)
    return f"Summary of {filename} (Pages: {page_list_str}):\n\n{summary}"