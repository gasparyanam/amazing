# Переменные
POETRY = poetry
PYTHON = $(POETRY) run python
CONFIG = ./config/config.txt

.PHONY: install run debug clean lint build

all: install build run

install:
	$(POETRY) install

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(POETRY) run python -m pdb a_maze_ing.py $(CONFIG)

build:
	$(POETRY) build
	cp dist/*.whl .

clean:
	rm -rf __pycache__ */__pycache__ .mypy_cache dist build *.egg-info
	rm -f *.whl *.tar.gz

lint:
	$(POETRY) run flake8 .
	$(POETRY) run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs