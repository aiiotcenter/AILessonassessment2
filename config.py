import os
from dotenv import load_dotenv

load_dotenv(os.path.join("app", ".env"))
API_KEY = os.getenv("GEMINI_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
DATABASE = os.getenv("DB_PATH")
