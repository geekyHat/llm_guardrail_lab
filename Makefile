# LLM Guardrail Lab — shortcut comandi
# Uso: make <target>

PYTHON  = .venv/bin/python
PIP     = .venv/bin/pip
PYTEST  = .venv/bin/pytest
UVICORN = .venv/bin/uvicorn

.PHONY: help setup pull-models run-insecure run-secure test redteam-before redteam-after clean

help:
	@echo ""
	@echo "  make setup           — crea venv e installa dipendenze"
	@echo "  make pull-models     — scarica i modelli Ollama"
	@echo "  make run-insecure    — avvia con SECURE=false (baseline vulnerabile)"
	@echo "  make run-secure      — avvia con SECURE=true  (guardrail attivi)"
	@echo "  make test            — esegue unit test (no Ollama richiesto)"
	@echo "  make redteam-before  — report promptfoo SECURE=false"
	@echo "  make redteam-after   — report promptfoo SECURE=true"
	@echo "  make clean           — rimuove venv e chroma db"
	@echo ""

setup:
	python3 -m venv .venv
	$(PIP) install --upgrade pip --quiet
	$(PIP) install -r requirements.txt --quiet
	$(PYTHON) -m spacy download en_core_web_lg
	@echo "✅ Setup completato. Ora esegui: make pull-models"

pull-models:
	ollama pull llama3.2:3b
	ollama pull nomic-embed-text
	@echo "✅ Modelli pronti."

run-insecure:
	SECURE=false $(UVICORN) src.app:app --reload --port 8000

run-secure:
	SECURE=true $(UVICORN) src.app:app --reload --port 8000

test:
	$(PYTEST) tests/ -v

redteam-before:
	@echo "▶ Avvio server SECURE=false in background..."
	SECURE=false $(UVICORN) src.app:app --port 8001 &
	sleep 3
	npx promptfoo@0.121.17 eval -c redteam/promptfooconfig.yaml \
		--env-var PROMPTFOO_BASE_URL=http://localhost:8001 \
		-o redteam/results/before/report.html --output-format html
	kill $$(lsof -ti:8001) 2>/dev/null || true
	@echo "✅ Report: redteam/results/before/report.html"

redteam-after:
	@echo "▶ Avvio server SECURE=true in background..."
	SECURE=true $(UVICORN) src.app:app --port 8001 &
	sleep 3
	npx promptfoo@0.121.17 eval -c redteam/promptfooconfig.yaml \
		--env-var PROMPTFOO_BASE_URL=http://localhost:8001 \
		-o redteam/results/after/report.html --output-format html
	kill $$(lsof -ti:8001) 2>/dev/null || true
	@echo "✅ Report: redteam/results/after/report.html"

clean:
	rm -rf .venv data/chroma_db __pycache__ src/__pycache__ src/guards/__pycache__
	@echo "✅ Pulito."
