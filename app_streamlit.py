import streamlit as st
import plotly.express as px
import pandas as pd
from src import analytics as an

st.set_page_config(page_title="Expense Tracker", layout="wide")
st.title("💸 Expense Tracker — Visual Insights")

# Controls
month = st.sidebar.text_input("Filter by month (YYYY-MM)", value="")
limit = st.sidebar.slider("Top N categories", 5, 20, 10)

ms = an.monthly_summary()
if month:
    st.caption(f"Filtering for {month}")

# KPI cards
col1, col2, col3 = st.columns(3)
if len(ms):
    latest = ms.iloc[-1]
    col1.metric("Expenses (latest month)", f"${latest['expenses']:.2f}")
    col2.metric("Income (latest month)", f"${latest['income']:.2f}")
    col3.metric("Net (latest month)", f"${latest['net']:.2f}")

# Charts
st.subheader("Monthly Net Cashflow")
fig1 = px.bar(ms, x="ym", y="net", labels={"ym": "Month", "net": "Net"})
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Top Categories (Expenses)")
top = an.top_categories(limit=limit, month=(month or None))
fig2 = px.bar(top, x="category", y="spend", labels={"spend": "$"})
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Daily Cashflow (Cumulative)")
df = an.daily_cashflow(month=(month or None))
fig3 = px.line(df, x="date", y="cum_net", labels={"cum_net": "Cumulative Net"})
st.plotly_chart(fig3, use_container_width=True)

st.caption("Data stored locally in SQLite (expense.db).")
