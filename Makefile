.PHONY: install test lint typecheck security compile check run

install:
	python3.11 -m venv .venv
	. .venv/bin/activate && pip install -e ".[dev]"

test:
	. .venv/bin/activate && pytest

lint:
	. .venv/bin/activate && ruff check .

typecheck:
	. .venv/bin/activate && mypy chronos_mesh

security:
	. .venv/bin/activate && bandit -r chronos_mesh

compile:
	. .venv/bin/activate && python -m compileall chronos_mesh

check: test lint typecheck security compile

run:
	. .venv/bin/activate && uvicorn chronos_mesh.main:app --reload
