from config import API_KEY
from google import genai

client = genai.Client(api_key = API_KEY)

def lesson_assistant(topic):
    response = client.models.generate_content(
        model= "gemini-2.5-flash", contents = topic
    )
    return response.text