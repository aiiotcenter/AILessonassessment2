from config import API_KEY
from google import genai
from google.genai.errors import ServerError
import time 
import random
import base64
from google.genai import types
from pydantic import BaseModel


client = genai.Client(api_key = API_KEY)

class Question(BaseModel):
    question: str
    options: list[str]
    answer: str


def lesson_assistant(topic, file = b""):
    if file != b"":
        api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash",
            contents= [topic, {"inline_data": {"mime_type": "application/pdf", "data": base64.b64encode(file).decode("utf-8")}}]
        )


    else:
        api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash",
            contents = topic
        )

    response = call_with_retry(api_call)
    return response.text

def quiz_generator(lesson):
    api_call = lambda: client.models.generate_content(
            model= "gemini-2.5-flash",
            contents = f"""Based on this lesson:
                        {lesson}
                        Generate 5 multiple choice questions. Each question must have exactly 4 options labeled A) B) C) D), 
                        and the answer field must be the letter (A, B, C, or D) of the correct option.""",   
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=list[Question],
            ),
        )
    response = call_with_retry(api_call)
    return response.text

def call_with_retry(api_call, max_attempts=4, base_delay=1):
    repeatable = [503, 500]
    for attempt in range(max_attempts):
        try:
            return api_call()
        except ServerError as e:
            if e.code not in repeatable:
                raise
            if attempt == (max_attempts - 1):
                raise

            time.sleep((base_delay * (2 ** attempt)) + (random.random()))
            