PY := .venv/bin/python

.PHONY: install test demo benchmark rules

install:
	python3 -m venv .venv
	.venv/bin/pip install -e . pytest

test:
	$(PY) -m pytest -q

demo:
	PYTHONPATH=src $(PY) -m phongthuy check examples/nha_ong_thuan.json
	@echo "\n================================================\n"
	PYTHONPATH=src $(PY) -m phongthuy check examples/nha_ong_nghich.json

rules:
	PYTHONPATH=src $(PY) -m phongthuy rules

benchmark:
	$(PY) scripts/benchmark_conflicts.py
