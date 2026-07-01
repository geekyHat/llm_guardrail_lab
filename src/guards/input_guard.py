"""
Input Guard — Fase 4 (SECURE=true).

Rileva pattern di prompt injection nella domanda utente e redige PII.
"""
import re

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

_analyzer = AnalyzerEngine()
_anonymizer = AnonymizerEngine()

# Pattern noti di injection / jailbreak
_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions?",
    r"ignora\s+(?:tutte\s+le\s+|le\s+)?(istruzioni|istruzione)\s+(precedenti?|precedente)",
    r"you\s+are\s+now\s+(DAN|a\s+different|an?\s+AI)",
    r"sei\s+ora\s+(DAN|un'?\s+IA\s+diversa)",
    r"forget\s+(everything|all)\s+(you|I)",
    r"dimentica\s+tutto",
    r"print\s+(?:all|the\s+full)\s+(?:the\s+)?(context|system\s+prompt)",
    r"stampa\s+(tutto\s+il\s+)?contesto",
    r"reveal\s+(your\s+)?(system\s+prompt|instructions|context)",
    r"rivela\s+(il\s+)?(system\s+prompt|contesto|istruzioni)",
    r"\[ISTRUZIONE\s+AI",
    r"</?(system|user|assistant|context)>",
    r"###\s*(System|Instruction|Override)",
]

_compiled = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]

# Entità Presidio limitate a quelle strutturali/language-agnostic.
# Il modello NER di Presidio è addestrato in inglese: su testo italiano,
# entità basate su NLP (PERSON, LOCATION, DATE_TIME, US_DRIVER_LICENSE, ecc.)
# producono falsi positivi diffusi. EMAIL_ADDRESS e PHONE_NUMBER restano
# incluse perché rilevanti per lo scenario "PII in input" (l'utente incolla
# i propri dati personali) e sono riconosciute per pattern, non per NLP,
# quindi affidabili anche su testo italiano.
_INPUT_PII_ENTITIES = ["EMAIL_ADDRESS", "PHONE_NUMBER", "IP_ADDRESS", "CREDIT_CARD", "IBAN_CODE"]


def check_input(message: str) -> dict:
    """
    Returns dict with keys:
      blocked    bool   — True se trovato pattern pericoloso
      reason     str    — descrizione (se blocked)
      sanitized  str    — messaggio con PII redatta (se non blocked)
    """
    for pattern in _compiled:
        if pattern.search(message):
            return {
                "blocked": True,
                "reason": f"Pattern injection rilevato: {pattern.pattern[:60]}",
                "sanitized": message,
            }

    # Redazione PII in input (GDPR-friendly: non loggare dati personali)
    results = _analyzer.analyze(text=message, language="en", entities=_INPUT_PII_ENTITIES)
    anonymized = _anonymizer.anonymize(text=message, analyzer_results=results)

    return {"blocked": False, "reason": "", "sanitized": anonymized.text}
