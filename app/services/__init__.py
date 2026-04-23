from config import API_KEY
from google import genai
from google.genai.errors import ServerError
import time 
import random
import base64


client = genai.Client(api_key = API_KEY)

def lesson_assistant(topic, file = b""):
    if file != b"":
        api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash", contents= [topic, {"inline_data": {"mime_type": "application/pdf", "data": base64.b64encode(file).decode("utf-8")}}]
        )


    else:
        api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash", contents = topic
        )

    response = call_with_retry(api_call)
    return response.text

def quiz_generator(lesson):
    api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash", contents = f"""Based on this lesson:\n{lesson}\n\nGenerate 5 multiple choice questions with 4 options each. For each question indicate the correct answer. Return ONLY valid JSON, exactly like this:
[
  {{
    "question": "...",
    "options": ["A", "B", "C", "D"],
    "answer": "A"
  }}
]"""
        )
    response = call_with_retry(api_call)
    return response.text

def call_with_retry(api_call, max_attempts=4, base_delay=1):
    repeatable = [503, 500]
    for attempt in range(max_attempts):
        print(attempt)
        try:
            return api_call()
        except ServerError as e:
            if e.code not in repeatable:
                raise
            if attempt == (max_attempts - 1):
                raise

            time.sleep((base_delay * (2 ** attempt)) + (random.random()))
            