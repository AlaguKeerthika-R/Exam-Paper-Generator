
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

client = Groq(api_key=API_KEY)

MODEL_NAME = "openai/gpt-oss-120b"


def generate_questions(
    chapter_text,
    chapter_name,
    difficulty,
    question_type,
    mcq_count=0,
    descriptive_count=0
):

    chapter_text = chapter_text[:25000]

    prompt = f"""
You are an expert educational question paper generator.

Generate questions using ONLY the educational material below.

CHAPTER: {chapter_name}
DIFFICULTY: {difficulty}
QUESTION TYPE: {question_type}

NUMBER OF MCQs: {mcq_count}
NUMBER OF DESCRIPTIVE QUESTIONS: {descriptive_count}

Generate exactly the requested number of questions.

Each MCQ must contain four options, a correct answer,
and an explanation.

Each descriptive question must contain an answer.

Avoid duplicate questions and do not invent information.

Return valid JSON:

{{
    "mcqs": [
        {{
            "question": "Question",
            "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
            "answer": "B) Option 2",
            "explanation": "Explanation"
        }}
    ],
    "descriptive": [
        {{
            "question": "Question",
            "answer": "Answer"
        }}
    ]
}}

Return empty lists for question types with zero requested questions.

STUDY MATERIAL:
{chapter_text}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
        max_completion_tokens=8192
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise ValueError("Groq returned an empty response.")

    result = json.loads(response_text)

    mcqs = result.get("mcqs", [])
    descriptive = result.get("descriptive", [])

    if len(mcqs) != mcq_count:
        raise ValueError(
            f"Expected {mcq_count} MCQs, received {len(mcqs)}."
        )

    if len(descriptive) != descriptive_count:
        raise ValueError(
            f"Expected {descriptive_count} descriptive questions, "
            f"received {len(descriptive)}."
        )

    for question in mcqs:
        if len(question.get("options", [])) != 4:
            raise ValueError("An MCQ must contain exactly four options.")

    return result
