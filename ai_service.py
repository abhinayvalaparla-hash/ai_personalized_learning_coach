
import os
import json
import re

from dotenv import load_dotenv
from google import genai


# =====================================
# 1. LOAD GEMINI API KEY
# =====================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )


# =====================================
# 2. GEMINI CLIENT CONFIGURATION
# =====================================

MODEL_NAME = "gemini-3.7-flash"

client = genai.Client(api_key=API_KEY)


# =====================================
# 3. EXTRACT JSON FROM AI RESPONSE
# =====================================

def extract_json(response_text):

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    # Remove Markdown code fences
    response_text = response_text.strip()

    response_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        response_text
    )

    response_text = re.sub(
        r"\s*```$",
        "",
        response_text
    )

    # Parse JSON
    try:
        return json.loads(response_text)

    except json.JSONDecodeError:

        # Try extracting JSON object
        start = response_text.find("{")
        end = response_text.rfind("}")

        if start != -1 and end != -1:

            json_text = response_text[start:end + 1]

            try:
                return json.loads(json_text)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON response from Gemini: {error}"
                )

        raise ValueError("Gemini did not return valid JSON.")


# =====================================
# 4. COMMON GEMINI API FUNCTION
# =====================================

def ask_gemini(prompt):

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        return extract_json(response.text)

    except Exception as error:

        raise Exception(
            f"Gemini API error: {str(error)}"
        )


# =====================================
# 5. GENERATE PERSONALIZED STUDY PLAN
# =====================================

def generate_study_plan(
    subject,
    goal,
    level,
    duration,
    daily_time
):

    prompt = f"""
You are an expert AI Personalized Learning Coach.

Create a personalized study plan for the student.

STUDENT DETAILS:

Subject: {subject}
Learning Goal: {goal}
Current Knowledge Level: {level}
Study Duration: {duration}
Daily Study Time: {daily_time}

INSTRUCTIONS:

1. Create a day-wise study plan.
2. Cover the subject from the student's current level.
3. Divide topics into manageable daily lessons.
4. Include practical activities and exercises.
5. Keep the plan realistic according to daily study time.
6. Return valid JSON only.
7. Do not include Markdown or extra text.

REQUIRED JSON FORMAT:

{{
    "title": "Personalized Study Plan",
    "overview": "Short overview of the learning plan",
    "days": [
        {{
            "day": 1,
            "topic": "Introduction to the subject",
            "objective": "What the student will learn",
            "duration_minutes": 45,
            "activities": [
                "Learn basic concepts",
                "Practice examples",
                "Complete exercises"
            ]
        }}
    ]
}}

IMPORTANT:

- Generate exactly the required number of days.
- Each day must have a unique topic.
- Duration must be a positive integer.
- Activities must be a list of strings.
- Return only valid JSON.
"""

    return ask_gemini(prompt)


# =====================================
# 6. GENERATE TOPIC QUIZ
# =====================================

def generate_topic_quiz(subject, topic, level):

    prompt = f"""
You are an expert quiz generator.

Generate exactly 5 multiple-choice questions.

STUDENT DETAILS:

Subject: {subject}
Topic: {topic}
Knowledge Level: {level}

INSTRUCTIONS:

1. Generate exactly 5 questions.
2. Each question must have 4 options.
3. Options must be A, B, C and D.
4. Only one option must be correct.
5. Provide a clear explanation for each answer.
6. Questions must match the student's knowledge level.
7. Return valid JSON only.
8. Do not include Markdown or extra text.

REQUIRED JSON FORMAT:

{{
    "questions": [
        {{
            "question": "What is Python?",
            "options": {{
                "A": "Programming language",
                "B": "Database",
                "C": "Operating system",
                "D": "Web browser"
            }},
            "correct_answer": "A",
            "explanation": "Python is a programming language."
        }}
    ]
}}

IMPORTANT:

- Generate exactly 5 questions.
- correct_answer must be A, B, C or D.
- Every question must have all four options.
- Explanation must be a string.
- Return only valid JSON.
"""

    return ask_gemini(prompt)


# =====================================
# 7. TEST THE GEMINI CONNECTION
# =====================================

if __name__ == "__main__":

    print("Testing Gemini API connection...")

    try:

        result = ask_gemini("""
        Return this JSON:
        {
            "status": "success",
            "message": "Gemini API connected successfully"
        }
        """)

        print("Gemini API Connection Successful!")
        print(result)

    except Exception as error:

        print("Gemini API Connection Failed!")
        print(error)
