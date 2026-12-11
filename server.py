from mcp.server.mcpserver import MCPServer
from search import find_topic as search_find_topic
from study_tools import summarize_notes as tool_summarize_notes

# Yerel MCP Sunucusunu başlat (MCP 2.x)
mcp = MCPServer("Course Notes Study Assistant")


@mcp.tool()
def find_topic(topic: str) -> str:
    """
    Search local lecture PDF notes for a given topic using TF-IDF.
    Returns up to three matching pages with document_id, PDF filename,
    page number, and a short text preview.
    """
    results = search_find_topic(topic)
    if not results:
        return f"No relevant pages found in the lecture notes for topic: '{topic}'."
    return str(results)


@mcp.tool()
def summarize_notes(document_id: str, pages: list[int]) -> str:
    """
    Summarize specific pages of a lecture PDF into 3-5 short bullet points
    with filename and page references. Accepts a maximum of 3 pages per call.
    """
    return tool_summarize_notes(document_id, pages)


@mcp.tool()
def create_quiz(document_id: str, pages: list[int]) -> str:
    """
    Generate three practice questions and a separate numbered answer key
    based strictly on the selected pages of a lecture PDF.
    """
    try:
        from study_tools import create_quiz as tool_create_quiz
        return tool_create_quiz(document_id, pages)
    except ImportError:
        return "create_quiz tool is not implemented yet by Member 3."


if __name__ == "__main__":
    # MCP sunucusunu stdio protokolü üzerinden çalıştır
    mcp.run(transport="stdio")