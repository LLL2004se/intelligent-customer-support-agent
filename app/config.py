import os

from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv(
    "APP_NAME",
    "Intelligent Customer Support & Operations Agent"
)

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "data/support_agent.db"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

# Required for administrator-only API endpoints.
# No default key: admin access must be explicitly configured.
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "").strip()