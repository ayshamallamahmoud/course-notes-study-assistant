import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing. Please add it to your .env file.")

client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_content_with_retry(contents, config=None, retries: int = 3):
    """Calls Gemini API with automatic retry on temporary 503/429 spikes."""
    for attempt in range(retries):
        try:
            return client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=config,
            )
        except APIError as e:
            if e.code in {429, 503} and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise


def generate_response(prompt: str) -> str:
    """Used by study_tools.py (summarize_notes and create_quiz) to generate text."""
    response = generate_content_with_retry(contents=prompt)
    return response.text or ""