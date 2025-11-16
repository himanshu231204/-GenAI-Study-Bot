# backend/gemini_client.py

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Set GEMINI_API_KEY in your .env")

genai.configure(api_key=API_KEY)

MODEL_TEXT = "gemini-2.0-flash"
MODEL_EMBED = "models/text-embedding-004"


def generate_text(prompt, temperature=0.2):
    response = genai.GenerativeModel(MODEL_TEXT).generate_content(
        prompt, 
        generation_config={"temperature": temperature}
    )
    return response.text


def get_embedding(text: str):
    response = genai.embed_content(
        model=MODEL_EMBED,
        content=text,
        task_type="retrieval_document"
    )
    return response['embedding']
