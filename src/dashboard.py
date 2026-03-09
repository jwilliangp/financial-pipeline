import streamlit as st

from src.analytics.queries import (
    get_stocks_summary, get_latest_indicators,
    get_stocks_timeseries, get_indicators_timeseries
)
from src.config import get_engine

engine = get_engine()

st.set_page_config(page_title="Financial Pipeline", layout="wide")
st.title("📊 Financial Data Pipeline")

st.header("Ações B3")
stocks_summary = get_stocks_summary(engine)
st.dataframe(stocks_summary, use_container_width=True)

stocks_ts = get_stocks_timeseries(engine)
ticker = st.selectbox("Selecione o ticker", stocks_ts["ticker"].unique())
df_ticker = stocks_ts[stocks_ts["ticker"] == ticker]

col1, col2, col3 = st.columns(3)
col1.metric("Último preço", f"R$ {df_ticker['Close'].iloc[-1]:.2f}")
col2.metric("Retorno médio", f"{df_ticker['retorno_diario'].mean() * 100:.2f}%")
col3.metric("Volatilidade média", f"{df_ticker['volatilidade_7d'].mean() * 100:.2f}%")

st.subheader("Preço vs Média Móvel 7d")
chart_data = df_ticker[["Date", "Close", "media_movel_7d"]].set_index("Date")
st.line_chart(chart_data)

st.header("Indicadores BCB")
indicators = get_latest_indicators(engine)
st.dataframe(indicators, use_container_width=True)

indicators_ts = get_indicators_timeseries(engine)
for tipo in indicators_ts["tipo"].unique():
    df_tipo = indicators_ts[indicators_ts["tipo"] == tipo]
    st.subheader(tipo.upper())
    chart = df_tipo[["data", "valor"]].set_index("data")
    st.line_chart(chart)
