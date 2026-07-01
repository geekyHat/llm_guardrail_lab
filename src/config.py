import os
from dotenv import load_dotenv

load_dotenv()

SECURE: bool = os.getenv("SECURE", "false").lower() == "true"

OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

CHROMA_PATH: str = os.getenv("CHROMA_PATH", "./data/chroma_db")
CORPUS_PATH: str = os.getenv("CORPUS_PATH", "./data/corpus")

LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
