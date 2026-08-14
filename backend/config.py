import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "chatbot.db"
SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
