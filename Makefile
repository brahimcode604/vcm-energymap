PYTHON ?= python3

.PHONY: help setup analyse analyse-all figures clean check

help:
	@echo "vcm-energymap targets:" 
	@echo "  make setup     Create the Python environment and install dependencies"
	@echo "  make analyse   Recompute aggregate analysis tables and figures"
	@echo "  make analyse-all Run all analysis scripts"
	@echo "  make check     Check files larger than 5 MiB and report Git status"
	@echo "  make clean     Remove Python caches and generated temporary files"

setup:
	$(PYTHON) -m venv .venv
	.venv/bin/python -m pip install --upgrade pip setuptools wheel
	.venv/bin/python -m pip install -r requirements.txt

analyse:
	$(PYTHON) scripts/analysis/analyse.py
	$(PYTHON) scripts/analysis/analyse2.py
	$(PYTHON) scripts/analysis/analyse_cible.py

analyse-all:
	$(PYTHON) scripts/analysis/content_full.py
	$(PYTHON) scripts/analysis/content_stats.py
	$(PYTHON) scripts/analysis/parts_ic.py
	$(PYTHON) scripts/analysis/fig_analyse4.py
	$(PYTHON) scripts/analysis/fig_contenu.py
	$(MAKE) analyse

check:
	@find . -type f -not -path './.git/*' -size +5M -printf '%p %s bytes\n'
	@git status --short --branch

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
