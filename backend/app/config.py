import os

def env(name, default=""):
    return os.getenv(name, default)

DATABASE_URL = env("DATABASE_URL", "sqlite:///./prmitra.db")
REDIS_URL = env("REDIS_URL", "redis://localhost:6379/0")
OLLAMA_URL = env("OLLAMA_URL", "http://localhost:11434")
MODEL = env("MODEL", "qwen2.5-coder:7b")
APP_ID = env("GITHUB_APP_ID")
KEY_PATH = env("GITHUB_PRIVATE_KEY_PATH")
WEBHOOK_SECRET = env("GITHUB_WEBHOOK_SECRET")
ADMIN_TOKEN = env("ADMIN_TOKEN")
MAX_DIFF_CHARS = int(env("MAX_DIFF_CHARS", "30000"))
DAILY_LIMIT = int(env("DAILY_LIMIT", "20"))
