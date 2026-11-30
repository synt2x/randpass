PYTHON ?= python
.DEFAULT_GOAL := help

.PHONY: help test install clean

help:
	@echo "randpass"
	@echo "  make test       run the test suite"
	@echo "  make install    install into the current Python environment"
	@echo "  make clean      remove caches and build artifacts"

test:
	$(PYTHON) -m pytest -q

install:
	$(PYTHON) -m pip install -e .

clean:
	rm -rf __pycache__ tests/__pycache__ .pytest_cache build dist *.egg-info
