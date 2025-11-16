# backend/__init__.py

from .gemini_client import generate_text, get_embedding
from .pdf_reader import extract_text_from_pdf
from .prompts import planner_prompt, summarize_prompt, flashcard_prompt

from .db import (
    init_db,
    save_flashcard,
    get_all_flashcards,
    search_similar,
    save_pomodoro,
    get_pomodoro_stats
)
