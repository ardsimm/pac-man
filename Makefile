VENV ?= .venv
CONFIG_FILE ?= data/config/config.json

WEB_BUILD_F ?= src/web/dist

$(VENV): pyproject.toml
	uv sync

run: install
	uv run python -m src $(CONFIG_FILE)

install: $(VENV)

web-build: 
	rm -rf $(WEB_BUILD_F)
	mkdir $(WEB_BUILD_F)
	zip -qr $(WEB_BUILD_F)/game.zip src assets data -x "src/web/*" "*__pycache__*"
		cp mazegenerator-2.1.0-py3-none-any.whl src/web/index.html src/web/main.js $(WEB_BUILD_F)

web-serve: web-build
	python3 -m http.server $(WEB_PORT) --directory $(WEB_BUILD_F)
	
	
debug: install
	uv run python -m pdb -m src

re: fclean install

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +

fclean: clean
	rm -rf .venv

flake8: install
	echo Running Flake8
	uv run python -m flake8 . --exclude=$(VENV)

mypy: install
	echo Running Mypy
	uv run python -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \
		--exclude \
		$(VENV);

lint: install flake8 mypy

mypy-strict: install
	echo Running Mypy
	uv run python -m mypy . --strict --exclude $(VENV)

lint-strict: flake8 mypy-strict

black: install
	uv run python -m black --line-length 79 .

.PHONY: run install debug re clean fclean flake8 mypy lint mypy-strict lint-strict black
