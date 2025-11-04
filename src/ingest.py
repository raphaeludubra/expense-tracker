import sys
import pandas as pd
from sqlalchemy import text
from dateutil.parser import parse
from .db import ENGINE
import logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)


def upsert_lookup(conn, table: str, name: str) -> int:
    # Try get id
    row = conn.execute(text(f"SELECT id FROM {table} WHERE name=:n"), {"n": name}).fetchone()
    if row:
        return row[0]
    return conn.execute(text(f"INSERT INTO {table}(name) VALUES (:n)"), {"n": name}).lastrowid


def ingest_csv(path: str):
    df = pd.read_csv(path)
    required = {"account", "account_type", "merchant", "category", "txn_date", "amount"}
    missing = required - set(df.columns)
    if missing:
        raise SystemExit(f"Missing columns: {missing}")

    with ENGINE.begin() as conn:
        # Ensure accounts exist
        for acct_name, acct_type in df[["account", "account_type"]].drop_duplicates().itertuples(index=False):
            conn.execute(
                text("INSERT OR IGNORE INTO accounts(name, type) VALUES (:n, :t)"),
                {"n": acct_name, "t": acct_type}
            )

        for row in df.itertuples(index=False):
            acct_id = conn.execute(
                text("SELECT id FROM accounts WHERE name=:n"), {"n": row.account}
            ).scalar_one()

            merch_id = upsert_lookup(conn, "merchants", str(row.merchant)) if pd.notna(row.merchant) else None
            cat_id = upsert_lookup(conn, "categories", str(row.category)) if pd.notna(row.category) else None

            # Normalize date
            d = parse(str(row.txn_date)).date().isoformat()
            desc = getattr(row, "description", None)
            amount = float(row.amount)

            # insert (stays the same, but now uniqueness will work)
            conn.execute(
                text("INSERT OR IGNORE INTO accounts(name, type) VALUES (:n, :t)"),
                {"n": acct_name, "t": acct_type},
            )

            # select (use name + type so it's unambiguous)
            acct_id = conn.execute(
                text("SELECT id FROM accounts WHERE name=:n AND type=:t"),
                {"n": row.account, "t": row.account_type},
            ).scalar_one()


            # Tags (semicolon-separated)
            tags = getattr(row, "tags", None)
            if isinstance(tags, str) and tags.strip():
                for t in [t.strip() for t in tags.split(";") if t.strip()]:
                    tag_id = upsert_lookup(conn, "tags", t)
                    tx_id = conn.execute(text("SELECT last_insert_rowid()")).scalar_one()
                    conn.execute(
                        text("INSERT OR IGNORE INTO transaction_tags(transaction_id, tag_id) VALUES (:tx, :tg)"),
                        {"tx": tx_id, "tg": tag_id},
                    )


if __name__ == "__main__":
    ingest_csv(sys.argv[1])

log.info("Initializing database at %s", DB_PATH)
log.info("Ingesting %s rows from %s", len(df), path)
