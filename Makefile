PYTHON ?= python3
VENV ?= .venv
VENV_PY := $(VENV)/bin/python
VENV_PIP := $(VENV)/bin/pip
VENV_UV := $(VENV)/bin/uv

.PHONY: install run debug clean vclean lint lint-strict ensure_uv ensure_venv

install: ensure_uv
	$(VENV_UV) sync

ensure_uv: ensure_venv
	@if [ ! -x "$(VENV_UV)" ]; then \
		$(VENV_PIP) install uv; \
	fi

ensure_venv:
	@if [ ! -d "$(VENV)" ]; then \
		$(PYTHON) -m venv $(VENV); \
	fi
	@if [ ! -x "$(VENV_PIP)" ]; then \
		$(VENV_PY) -m pip install --upgrade pip; \
	fi

run: #install
	uv run src config.json

debug:
	uv run python -m pdb -m src

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

vclean:
	rm -rf .venv

lint:
	uv run flake8 src
	uv run mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 src
	uv run mypy src --strict
