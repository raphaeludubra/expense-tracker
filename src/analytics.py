import pandas as pd
from sqlalchemy import text
from .db import ENGINE
from typing import Optional



def monthly_summary():
    q = text(
        """
        SELECT substr(txn_date,1,7) AS ym,
               SUM(CASE WHEN amount < 0 THEN -amount ELSE 0 END) AS expenses,
               SUM(CASE WHEN amount > 0 THEN  amount ELSE 0 END) AS income,
               SUM(amount) AS net
        FROM transactions
        GROUP BY 1
        ORDER BY 1
        """
    )
    return pd.read_sql(q, ENGINE)


def top_categories(limit: int = 10, month: Optional[str] = None):
    where = "WHERE amount < 0"
    params = {}
    if month:
        where += " AND substr(txn_date,1,7)=:m"
        params["m"] = month

    q = text(
        f"""
        SELECT c.name AS category, ROUND(SUM(-amount),2) as spend
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        {where}
        GROUP BY c.name
        ORDER BY spend DESC
        LIMIT :lim
        """
    )
    params["lim"] = limit
    return pd.read_sql(q, ENGINE, params=params)


def daily_cashflow(month: Optional[str] = None):
    where = ""
    params = {}
    if month:
        where = "WHERE substr(txn_date,1,7)=:m"
        params["m"] = month

    q = text(
        f"""
        SELECT txn_date as date, SUM(amount) AS net
        FROM transactions
        {where}
        GROUP BY 1
        ORDER BY 1
        """
    )
    df = pd.read_sql(q, ENGINE, params=params)
    df["cum_net"] = df["net"].cumsum()
    return df
