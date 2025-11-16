# backend/prompts.py

def planner_prompt(subjects, hours, weak_topics):
    return f"""
Create a 7-day study plan.
Subjects: {subjects}
Hours per day: {hours}
Weak topics: {weak_topics}

Format:
Day 1:
- Morning:
- Afternoon:
- Evening:
Tips:
"""

def summarize_prompt(text):
    return f"""
Summarize the following notes in clean bullet points.
Then generate 5 short exam-level Q&A.

Text:
{text}
"""

def flashcard_prompt(chunk):
    return f"""
Generate 6 flashcards (Q/A pairs) from this text:

{chunk}

Format:
Q1: ...
A1: ...
"""
