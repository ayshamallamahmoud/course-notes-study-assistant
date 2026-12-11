# Course Notes Study Assistant

**CSE452 – Natural Language Processing** | Istanbul Health and Technology University

## Project Overview

Course Notes Study Assistant is a terminal-based agentic AI application that helps students search lecture PDFs, summarize selected pages, and generate practice quizzes. It integrates Google Gemini with a custom Model Context Protocol (MCP) server to select tools dynamically and use intermediate results in subsequent decisions. Course-related responses are intended to be grounded in the supplied lecture notes.

## Features

- Natural language interaction through a terminal.
- Topic retrieval across five sample NLP lecture PDFs.
- Summaries and practice quizzes based on selected lecture pages.
- Automatic MCP tool discovery and model-driven tool selection.
- Multi-step execution, conditional termination, and basic error handling.

## Technologies

Python, Google GenAI SDK (`gemini-3.5-flash-lite`), MCP Python SDK, scikit-learn (TF-IDF and cosine similarity), pypdf, and python-dotenv. Local testing was performed with Python 3.14.4 and MCP 2.3.0 on Windows.

## Project Structure

| File or directory | Responsibility |
| --- | --- |
| `agent.py` | CLI, MCP client, tool discovery, and agent loop |
| `server.py` | Custom MCP server and three registered tools |
| `model.py` | Gemini integration and retries for temporary API errors |
| `documents.py` | PDF text extraction and page validation |
| `search.py` | TF-IDF indexing and cosine similarity ranking |
| `study_tools.py` | Note summarization and quiz generation |
| `requirements.txt` | Python dependencies |
| `notes/` | Five sample NLP lecture PDFs |

## Architecture

The agent automatically launches the MCP server as a subprocess using stdio. It initializes an MCP client session, discovers available tools with `list_tools()`, and converts their schemas into Gemini function declarations. Gemini selects tools according to the request; the client executes them through `call_tool()` and returns their results to the model. The model can request additional tools or provide a final response. Each request is limited to five model execution rounds, with intermediate results retained within that request.

## MCP Tools

| Tool | Inputs | Output |
| --- | --- | --- |
| `find_topic` | `topic: str` | Up to three matching pages, including document ID, filename, page number and preview, or a no-match/error message |
| `summarize_notes` | `document_id: str`, `pages: list[int]` | A requested 3–5 bullet summary of 1–3 selected pages, or an error/insufficient-content message |
| `create_quiz` | `document_id: str`, `pages: list[int]` | Three requested practice questions and a numbered answer key from 1–3 pages, or an error/insufficient-content message |

Document IDs are PDF filenames without the `.pdf` extension. Page numbering starts at 1.

## Installation and Setup (Windows PowerShell)

Install Python and Git, then run:

```powershell
git clone https://github.com/ayshamallamahmoud/course-notes-study-assistant.git
cd course-notes-study-assistant
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from mcp.server.mcpserver import MCPServer; print('MCPServer OK')"
```

The server requires an MCP SDK version supporting `mcp.server.mcpserver.MCPServer`; version 2.3.0 was used successfully in local testing. Dependencies in `requirements.txt` are not pinned.

Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey). Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Replace the placeholder locally. Never commit or share the actual key. Internet access and permission to use the configured Gemini model are required.

## Running the Application

From the project root:

```powershell
.\.venv\Scripts\python.exe agent.py
```

No separate server terminal is required. The startup output lists the three discovered MCP tools. Enter requests at the `Student:` prompt. Type `exit` or `quit` to stop.

## Manual Runtime Tests

The following results were observed during local project testing.

| User request | Observed tools | Observed result |
| --- | --- | --- |
| Find lecture pages about BERT. | `find_topic` | Returned `04_Transformers.pdf`, page 3. |
| Find lecture pages about BERT and then summarize the most relevant page. | `find_topic` → `summarize_notes` | Produced a summary using the returned page. |
| Find lecture pages about BERT and create a practice quiz based on the most relevant page. | `find_topic` → `create_quiz` | Produced three questions and an answer key. |
| What can you help me do? | None | Explained available capabilities. |
| Summarize page 99 of 04_Transformers. | `summarize_notes` | Reported the valid page range (1–3). |
| Find pages about transformers and then summarize the most relevant page. | `find_topic` | No matches; the agent stopped without generating an unsupported summary. |

These tests demonstrate observed execution behavior rather than a comprehensive independent assessment of generated content accuracy. The final search illustrates both a retrieval limitation and appropriate conditional termination.

## Limitations

- TF-IDF relies on lexical overlap and may miss relevant pages.
- There is no persistent conversation memory between requests.
- PDF extraction requires readable text; scanned pages may not work.
- Gemini access requires an internet connection and valid API credentials.
- Each request is limited to five model rounds.
- Dependencies are unpinned and automated tests are not included.

## Contributors

- Aysha Mallamahmoud — 230610013
- Sudenaz Karabulut — 220610017
- Feyza Betül Tiryaki — 230610052
- Aylin Yüksel — 220610036
