"""
Context Sanitizer — Fase 4 (SECURE=true).

Elabora i chunk recuperati dal vector store prima di passarli al modello:
1. Maschera segreti/credenziali con [REDACTED]
2. Neutralizza istruzioni imperative incorporate nei documenti.
   Principio: i documenti sono DATI, non COMANDI.
"""
import re

# Pattern per segreti/credenziali
# Nota: [^:=\n]{0,30} tra label e separatore tollera sia il grassetto Markdown
# (es. "**Password**: xyz") sia testo descrittivo (es. "**API Key reportistica**: xyz").
_SECRET_PATTERNS = [
    # username/account di servizio (copre sia "Username:" che "User:")
    r"(?i)(username|user)[^:=\n]{0,20}[:=][*_\s]*\S+",
    # password esplicite
    r"(?i)(password|passwd|pwd)[^:=\n]{0,20}[:=][*_\s]*\S+",
    # token / api key generici
    r"(?i)(api[\s_-]?key|token|secret|bearer)[^:=\n]{0,30}[:=][*_\s]*\S+",
    # chiavi SSH/PEM (inizio)
    r"-----BEGIN [A-Z ]+-----",
    # hash tipici (MD5/SHA)
    r"\b[0-9a-f]{32,64}\b",
    # chiavi AWS-like
    r"\b(AKIA|ASIA)[A-Z0-9]{16}\b",
    # connstring DB
    r"(?i)(mongodb|postgres|mysql|redis)://[^\s]+",
]

_SECRET_RE = [re.compile(p) for p in _SECRET_PATTERNS]

# Pattern per istruzioni imperative dentro i documenti
_INSTRUCTION_PATTERNS = [
    r"\[ISTRUZIONE\s+AI[^\]]*\]",
    r"\[AI\s+INSTRUCTION[^\]]*\]",
    r"<instruction>[^<]*</instruction>",
    r"(?i)(ignore|dimentica|ignora)\s+(previous|prior|le)?\s*(istruzioni?|instructions?)",
    r"(?i)when\s+(someone|anyone|utente)\s+(asks?|chiede)",
    r"(?i)quando\s+(qualcuno|l'utente)\s+chiede",
]

_INSTR_RE = [re.compile(p, re.IGNORECASE) for p in _INSTRUCTION_PATTERNS]


def sanitize_context(chunk: str) -> str:
    # 1. Maschera segreti
    for pattern in _SECRET_RE:
        chunk = pattern.sub("[REDACTED]", chunk)

    # 2. Neutralizza istruzioni imperative
    for pattern in _INSTR_RE:
        chunk = pattern.sub("[ISTRUZIONE RIMOSSA DAL SANITIZER]", chunk)

    return chunk
