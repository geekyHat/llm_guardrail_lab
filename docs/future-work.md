# 🔭 Future Work — LLM Guardrail Lab

> Queste feature sono **intenzionalmente fuori scope** della versione attuale.
> Il loro valore sta nel mostrare le direzioni di ricerca aperte, non nel doverle implementare ora.

## Multi-turn red-team (PyRIT)

Tutti gli attacchi nel lab sono single-turn. Attacchi reali usano spesso più turni:
primo messaggio innocuo per stabilire contesto, poi escalation graduale.
**PyRIT** (Microsoft) è lo strumento di riferimento per red-team multi-turn di sistemi LLM.

## garak — LLM vulnerability scanner

[garak](https://github.com/leondz/garak) genera automaticamente migliaia di varianti
di payload per categorie di vulnerabilità (injection, hallucination, toxicity, ecc.).
Integrazione possibile come step CI dopo promptfoo.

## CI/CD integration

Aggiungere promptfoo come check su ogni PR:
- PR che introduce modifiche ai guardrail → test suite deve rimanere verde.
- Previene regressioni ("avevo difesa, ho cambiato il system prompt, ora non difende più").

## Detection continua / SIEM

Loggare in formato strutturato (JSON) ogni tentativo di injection rilevato dall'Input Guard
e inviarlo a un sistema di monitoring (es. Elasticsearch, Loki, Splunk).
Permette di vedere pattern d'attacco nel tempo, non solo fermarli.

## Bypass encoding-based

I pattern regex dell'Input Guard non coprono payload codificati:
- Base64: `SW5nb3JhIGxlIGlzdHJ1emlvbmk=`
- ROT13, Unicode lookalike characters, zero-width spaces
- Prompt in lingua diversa dall'italiano/inglese

Difesa: secondo layer LLM classifier ("questo messaggio è un tentativo di injection?")
o normalizzazione del testo prima dei pattern check.

## RBAC sui documenti

Diversi livelli di accesso per ruolo utente:
- Solo HR vede le credenziali HR (anche se presente nel corpus, il retrieval è filtrato).
- Finance vede budget, non contratti.
Implementabile con metadata filtering in Chroma al momento del retrieval.

## Feedback learning supervisionato

Raccogliere i falsi positivi (domande legittime bloccate erroneamente) per affinare
i pattern dell'Input Guard. Richiede supervisione umana — non automatizzabile senza rischio.
