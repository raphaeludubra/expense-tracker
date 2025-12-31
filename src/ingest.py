import sys
import pandas as pd
from sqlalchemy import text
from dateutil.parser import parse
import logging
from .db import ENGINE

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)

def upsert_lookup(conn, table: str, name: str) -> int:
    row = conn.execute(text(f"SELECT id FROM {table} WHERE name=:n"), {"n": name}).fetchone()
    if row:
        return row[0]
    return conn.execute(text(f"INSERT INTO {table}(name) VALUES (:n)"), {"n": name}).lastrowid

def ingest_csv(path: str):
    df = pd.read_csv(path)
    log.info("Ingesting %s rows from %s", len(df), path)   # ✅ correct place

    required = {"account","account_type","merchant","category","txn_date","amount"}
    missing = required - set(df.columns)
    if missing:
        raise SystemExit(f"Missing columns: {missing}")

    inserted = 0
    with ENGINE.begin() as conn:
        for acct_name, acct_type in df[["account","account_type"]].drop_duplicates().itertuples(index=False):
            conn.execute(
                text("INSERT OR IGNORE INTO accounts(name, type) VALUES (:n, :t)"),
                {"n": acct_name, "t": acct_type},
            )

        for row in df.itertuples(index=False):
            acct_id = conn.execute(
                text("SELECT id FROM accounts WHERE name=:n AND type=:t"),
                {"n": row.account, "t": row.account_type},
            ).scalar_one()

            merch_id = upsert_lookup(conn, "merchants", str(row.merchant)) if pd.notna(row.merchant) else None
            cat_id   = upsert_lookup(conn, "categories", str(row.category)) if pd.notna(row.category) else None

            d = parse(str(row.txn_date)).date().isoformat()
            desc = getattr(row, "description", None)
            amount = float(row.amount)

            conn.execute(
                text("""
                    INSERT INTO transactions(account_id, merchant_id, category_id, amount, currency, txn_date, description)
                    VALUES (:a, :m, :c, :amt, 'CAD', :d, :desc)
                """),
                {"a": acct_id, "m": merch_id, "c": cat_id, "amt": amount, "d": d, "desc": desc},
            )
            inserted += 1

            tags = getattr(row, "tags", None)
            if isinstance(tags, str) and tags.strip():
                tx_id = conn.execute(text("SELECT last_insert_rowid()")).scalar_one()
                for t in [t.strip() for t in tags.split(";") if t.strip()]:
                    tag_id = upsert_lookup(conn, "tags", t)
                    conn.execute(
                        text("INSERT OR IGNORE INTO transaction_tags(transaction_id, tag_id) VALUES (:tx, :tg)"),
                        {"tx": tx_id, "tg": tag_id},
                    )

    log.info("Ingest completed: %s transactions inserted.", inserted)

if __name__ == "__main__":
    ingest_csv(sys.argv[1])



