import os
from pathlib import Path

APP_NAME = "LegalLens AI"
DB_PATH = Path(os.getenv("LEGALLENS_DB", str(Path(__file__).parent.parent / "data" / "legallens.db")))
OLLAMA_ENABLED = os.getenv("OLLAMA_ENABLED", "false").lower() == "true"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "90"))
ALLOWED_ORIGINS = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "http://127.0.0.1:5500").split(",") if x.strip()]
NOTICE = "Legal research aid only, not legal advice. Coverage may be incomplete or outdated. Verify every proposition against the linked primary source and current law."
