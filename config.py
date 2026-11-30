
import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

APP_NAME = "AI Study Assistant"


def check_api_keys():
    return {
        "Gemini": bool(GEMINI_API_KEY),
        "OpenAI": bool(OPENAI_API_KEY)
    }
