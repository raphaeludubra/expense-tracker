# 💸 Expense Tracker — Python + SQL + Visual Insights

A lightweight personal finance tracker built with **Python**, **SQLite/SQLAlchemy**, **pandas**, and a **Streamlit** dashboard.

## Quick Start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.db
python -m src.ingest data/sample_transactions.csv
streamlit run app_streamlit.py

Features

    CSV ingest with auto-lookup for accounts/categories/merchants/tags

    Monthly cashflow, top categories, daily cumulative net

    SQLite (zero-setup local storage)

    Clean layers: storage · ingest · analytics · UI

Tech Stack

Python · pandas · SQLAlchemy · Streamlit · Plotly · SQLite

Structure
src/        # db, ingest, analytics, models
data/       # sample CSV
schema.sql  # SQLite schema

Notes

    Expenses = negative, Income = positive

    Accounts are unique by (name, type) to avoid duplicates

Roadmap

    Budgets with red/green indicator

    Merchant→Category rules editor

    Docker & simple cloud deploy
```
