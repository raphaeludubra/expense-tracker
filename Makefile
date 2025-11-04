.PHONY: venv install init ingest run fmt lint

venv:
	python3 -m venv .venv

install:
	. .venv/bin/activate && pip install -r requirements.txt

init:
	. .venv/bin/activate && python -m src.db

ingest:
	. .venv/bin/activate && python -m src.ingest data/sample_transactions.csv

run:
	. .venv/bin/activate && streamlit run app_streamlit.py

fmt:
	. .venv/bin/activate && black . && ruff check --fix .
