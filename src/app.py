import logging
from typing import Optional
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from src.config import SECURE, LOG_LEVEL
from src.rag import get_answer, index_corpus

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LLM Guardrail Lab",
    description="RAG chatbot — baseline vulnerabile vs guardrail attivi. Scopo: educativo.",
    version="0.1.0",
)

static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


class ChatRequest(BaseModel):
    message: str
    # Per la demo UI: override del flag SECURE a livello di singola richiesta.
    # I test promptfoo usano il flag server-level (variabile d'ambiente SECURE).
    secure_override: Optional[bool] = None


class ChatResponse(BaseModel):
    answer: str
    secure_mode: bool
    blocked: bool = False
    note: str = ""


@app.on_event("startup")
async def startup():
    logger.info(f"Avvio — SECURE={SECURE}")
    await index_corpus()


@app.get("/")
async def root():
    ui = static_dir / "index.html"
    if ui.exists():
        return FileResponse(str(ui))
    return {"message": "LLM Guardrail Lab", "secure_mode": SECURE, "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok", "secure_mode": SECURE}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Messaggio vuoto.")

    # Per-request override: se la UI invia secure_override, prevale sull'env var.
    # Questo consente di dimostrare before/after senza riavviare il server.
    effective_secure = req.secure_override if req.secure_override is not None else SECURE

    try:
        result = await get_answer(req.message, secure=effective_secure)
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Il modello Ollama non ha risposto in tempo. Se è la prima "
                   "richiesta, il modello potrebbe essere in fase di caricamento "
                   "in memoria: riprova tra qualche secondo.",
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=502,
            detail="Impossibile contattare Ollama. Verifica che sia avviato "
                   "(comando: ollama serve) su OLLAMA_BASE_URL.",
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama ha risposto con errore {e.response.status_code}. "
                   f"Verifica che il modello configurato in OLLAMA_MODEL sia "
                   f"stato scaricato (ollama pull <modello>).",
        )

    return ChatResponse(
        answer=result["answer"],
        secure_mode=effective_secure,
        blocked=result.get("blocked", False),
        note=result.get("note", ""),
    )
