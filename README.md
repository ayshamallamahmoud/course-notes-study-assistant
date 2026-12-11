# Course Notes Study Assistant

A Python project that helps students find topics in lecture PDFs, summarize selected pages, and generate practice quizzes. The PDF reader and topic search are ready for integration. The MCP server, summaries, quizzes, and agent are the next parts to connect.

## 1. Clone the project


```powershell
git clone https://github.com/ayshamallamahmoud/course-notes-study-assistant.git
cd course-notes-study-assistant
```

If you already cloned the repo, open your existing project folder in VS Code.


## 3. Set up Python

From the project folder, create a virtual environment:

```powershell
py -m venv .venv
```

```powershell
git fetch origin
git merge origin/main
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Check that the shared code works

Run the topic search:

```powershell
.\.venv\Scripts\python.exe search.py
```

Enter `bert`. With the sample PDFs in `notes/`, you should see `04_Transformers.pdf`, page 3, followed by a short preview.

To use a lecture page in the summary or quiz tool:

```python
from documents import get_pages

page = get_pages("04_Transformers", [2])[0]
print(page["text"])
```

The document ID is the filename without `.pdf`. Page numbers start at 1. The PDF reader and search run locally without an API key.
