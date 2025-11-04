from pathlib import Path
from sqlalchemy import create_engine, text
import logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)


DB_PATH = Path("./expense.db").resolve()
ENGINE = create_engine(f"sqlite:///{DB_PATH}", future=True)
SCHEMA_SQL = Path("schema.sql").read_text()

def init_db():
    DB_PATH.unlink(missing_ok=True)
    with ENGINE.begin() as conn:
        for stmt in SCHEMA_SQL.split(';'):
            s = stmt.strip()
            if s:
                conn.execute(text(s))

    # Seed a couple of default categories/accounts
    with ENGINE.begin() as conn:
        conn.execute(
            text("INSERT OR IGNORE INTO accounts(name,type,currency) VALUES (:n,:t,'CAD')"),
            [{"n": "Checking", "t": "checking"}, {"n": "Credit", "t": "credit"}]
        )

        base_cats = [
            "Groceries", "Coffee", "Transport", "Shopping",
            "Income", "Entertainment", "Utilities", "Education"
        ]
        conn.execute(
            text("INSERT OR IGNORE INTO categories(name) VALUES (:n)"),
            [{"n": c} for c in base_cats]
        )

if __name__ == "__main__":
    init_db()
    print(f"Initialized DB at {DB_PATH}")

log.info("Initializing database at %s", DB_PATH)
log.info("Ingesting %s rows from %s", len(df), path)
