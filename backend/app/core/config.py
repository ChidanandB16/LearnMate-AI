import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# Serverless hosts mount the code read-only and hand out a temp disk instead, so
# writable paths move there automatically.
SERVERLESS = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))
TEMP_ROOT = Path("/tmp/learnmate")


def _path(value: str, default: Path) -> str:
    # Relative paths in .env are resolved from backend/, not from the shell's cwd.
    path = Path(value) if value else default
    return str(path if path.is_absolute() else BASE_DIR / path)


class Settings:
    gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    embedding_model = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    index_path = _path(
        os.getenv("INDEX_PATH", ""),
        TEMP_ROOT / "index" if SERVERLESS else BASE_DIR / "index_store",
    )
    upload_dir = _path(
        os.getenv("UPLOAD_DIR", ""),
        TEMP_ROOT / "uploads" if SERVERLESS else BASE_DIR / "uploads",
    )
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


settings = Settings()

for directory in (settings.upload_dir, settings.index_path):
    try:
        Path(directory).mkdir(parents=True, exist_ok=True)
    except OSError:
        # Read-only filesystem: the directory only has to exist when we write to it.
        pass
