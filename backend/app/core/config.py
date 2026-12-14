import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

def _path(value: str, default: Path) -> str:
    # Relative paths in .env are resolved from backend/, not from the shell's cwd.
    path = Path(value) if value else default
    return str(path if path.is_absolute() else BASE_DIR / path)

class Settings:
    gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    embedding_model = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    chroma_path = _path(os.getenv("CHROMA_PATH", ""), BASE_DIR / "chroma_db")
    upload_dir = _path(os.getenv("UPLOAD_DIR", ""), BASE_DIR / "uploads")
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

settings = Settings()
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
