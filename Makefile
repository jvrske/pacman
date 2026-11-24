.PHONY: install run debug clean lint

install:
	@pip install --break-system-packages -r requirements.txt

run:
	@python3 src/pac-man.py src/config.json

debug:
	@python3 -m pdb src/pac-man.py src/config.json

clean:
	@rm -rf .mypy_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +

lint:
	@flake8 .
	@mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs