import argparse
from .db import init_db
from .ingest import ingest_csv
from . import analytics as an
parser = argparse.ArgumentParser("expense-cli")
sub = parser.add_subparsers(dest="cmd", required=True)
sub.add_parser("init")
p_ing = sub.add_parser("ingest")
p_ing.add_argument("csv")
sub.add_parser("monthly")
if __name__ == "__main__":
    args = parser.parse_args()
if args.cmd == "init":
    init_db(); print("DB initialized.")
elif args.cmd == "ingest":
    ingest_csv(args.csv); print("Ingested.")
elif args.cmd == "monthly":
    print(an.monthly_summary())