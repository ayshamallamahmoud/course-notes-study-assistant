from mcp.server.mcpserver import MCPServer

from search import find_topic as search_find_topic
from study_tools import create_quiz as tools_create_quiz
from study_tools import summarize_notes as tools_summarize_notes

mcp = MCPServer("Course Notes Study Assistant")


@mcp.tool()
def find_topic(topic: str) -> list[dict] | str:
    """Find lecture PDF pages that discuss a topic. Returns document_id, filename, page number, and short previews."""
    try:
        results = search_find_topic(topic)
        if not results:
            return f"No relevant lecture pages found for topic: '{topic}'."
        return results
    except ValueError as e:
        return f"Error: {str(e)}"


@mcp.tool()
def summarize_notes(document_id: str, pages: list[int]) -> str:
    """Summarize 1 to 3 selected pages from a lecture PDF. Requires document_id (e.g., '04_Transformers') and a list of page numbers."""
    return tools_summarize_notes(document_id, pages)


@mcp.tool()
def create_quiz(document_id: str, pages: list[int]) -> str:
    """Create 3 practice questions with a separate answer key from 1 to 3 selected pages of a lecture PDF."""
    return tools_create_quiz(document_id, pages)


if __name__ == "__main__":
    mcp.run()