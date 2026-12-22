from datetime import date

from dotenv import load_dotenv
from google import genai
from google.genai import types

import database

load_dotenv()

def get_advice(plan, question=""):
    def mark_subject_done(subject_name: str) -> str:
        """Mark a subject as studied today. Use only when the student says they finished it."""
        for p in plan:
            if p["name"].lower() == subject_name.lower():
                database.mark_done(p["name"], p["study_hours"])
                return "saved"
        return "subject not found"

    def add_new_subject(name: str, difficulty: str, exam_date: str) -> str:
        """Add a subject. difficulty: Easy, Medium or Hard. exam_date: YYYY-MM-DD."""
        if difficulty not in ("Easy", "Medium", "Hard"):
            return "invalid difficulty"
        try:
            day = date.fromisoformat(exam_date)
        except ValueError:
            return "invalid date"
        if day < date.today():
            return "date is in the past"
        ok = database.add_subject(name, difficulty, day)
        return "added" if ok else "already exists"

    lines = "\n".join(
        f"- {p['name']}: {p['difficulty']}, {p['days_left']} days left, "
        f"{p['study_hours']} hours today" for p in plan)
    prompt = f"""You are a study planner agent. Reply in simple Bangla, briefly.
Today is {date.today()}.
Today's plan:
{lines}
Use tools when the student reports progress or asks to add a subject.
If details are missing, ask instead of guessing.
Student: {question or 'Give me advice for today.'}"""

    config = types.GenerateContentConfig(
        tools=[mark_subject_done, add_new_subject])
    error = None
    for model in ["gemini-3.8-flash", "gemini-3.5-flash-lite"]:
        try:
            client = genai.Client()
            response = client.models.generate_content(
                model=model, contents=prompt, config=config)
            return response.text
        except Exception as e:
            error = e
    return f"এখন AI পাওয়া যাচ্ছে না। ({error})"