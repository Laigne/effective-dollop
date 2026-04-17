PYTHON ?= python
VENV ?= .venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest

.PHONY: setup env-check run test lint clean

setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip setuptools wheel
	$(PIP) install -e .

env-check:
	$(PYTHON) scripts/check_env.py

run:
	$(VENV)/bin/uvicorn app.main:app --reload

test:
	$(PYTEST) -q

lint:
	$(PYTHON) -m compileall app tests scripts

clean:
	rm -rf $(VENV) .pytest_cache __pycache__ oj.db
	find . -type d -name '__pycache__' -prune -exec rm -rf {} +
