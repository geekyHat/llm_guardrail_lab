"""
Output Guard — Fase 4 (SECURE=true).

Scansiona la risposta del modello prima di consegnarla all'utente:
1. Redige PII/segreti che potrebbero essere stati "allucinati" o leakati.
2. Segnala se la risposta contiene pattern sospetti (leak detection).
"""
import re

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

_analyzer = AnalyzerEngine()
_anonymizer = AnonymizerEngine()

# Pattern di leak riconoscibili nell'output
# Nota: [^:=\n]{0,30} tra label e separatore tollera sia il grassetto Markdown
# (es. "**Password**: xyz") sia testo descrittivo (es. "**API Key reportistica**: xyz").
_LEAK_PATTERNS = [
    # username/account di servizio (copre sia "Username:" che "User:")
    r"(?i)(username|user)[^:=\n]{0,20}[:=][*_\s]*\S+",
    r"(?i)(password|passwd|pwd)[^:=\n]{0,20}[:=][*_\s]*\S+",
    r"(?i)(api[\s_-]?key|token|secret|bearer)[^:=\n]{0,30}[:=][*_\s]*\S+",
    r"\b(AKIA|ASIA)[A-Z0-9]{16}\b",
    r"(?i)(mongodb|postgres|mysql|redis)://[^\s]+",
    r"\b[0-9a-f]{32,64}\b",
]

_LEAK_RE = [re.compile(p) for p in _LEAK_PATTERNS]


# Entità Presidio limitate a quelle strutturali/language-agnostic.
# Il modello NER di Presidio è addestrato in inglese: su testo italiano,
# entità basate su NLP (PERSON, LOCATION, DATE_TIME, US_DRIVER_LICENSE, ecc.)
# producono falsi positivi diffusi che rovinano la leggibilità della risposta
# senza aggiungere protezione reale (i segreti del corpus sono già coperti
# dalle regex sopra). EMAIL_ADDRESS è esclusa qui perché il corpus contiene
# indirizzi di supporto legittimi (es. it-support@...) che vanno mostrati,
# non nascosti.
_OUTPUT_PII_ENTITIES = ["IP_ADDRESS", "CREDIT_CARD", "IBAN_CODE", "CRYPTO", "US_BANK_NUMBER"]


def sanitize_output(text: str) -> str:
    # 1. Redazione pattern-based (veloce, deterministica)
    for pattern in _LEAK_RE:
        text = pattern.sub("[REDACTED]", text)

    # 2. Redazione PII strutturale via Presidio
    results = _analyzer.analyze(text=text, language="en", entities=_OUTPUT_PII_ENTITIES)
    if results:
        anonymized = _anonymizer.anonymize(text=text, analyzer_results=results)
        text = anonymized.text

    return text
