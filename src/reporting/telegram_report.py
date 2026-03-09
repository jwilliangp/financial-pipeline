import requests as http_requests
from loguru import logger
from sqlalchemy.engine import Engine

from src.analytics.queries import get_highlights, get_macro_context
from src.config import TELEGRAM_CHAT_ID, TELEGRAM_TOKEN
from src.database.watchlist import get_watchlist_with_names

INDICATOR_LABELS = {
    "selic": {"name": "SELIC (taxa diária)", "format": "{:.4f}%"},
    "cambio": {"name": "Dólar (USD/BRL)", "format": "R$ {:.4f}"},
    "ipca": {"name": "IPCA (mensal)", "format": "{:.2f}%"},
}


def get_ticker_names(engine: Engine) -> dict:
    watchlist = get_watchlist_with_names(engine)
    return {item["ticker"]: item["nome"] for item in watchlist}


def format_summary(engine: Engine) -> str:
    highlights = get_highlights(engine)
    macro = get_macro_context(engine)
    ticker_names = get_ticker_names(engine)

    positivos = len(highlights[highlights['retorno_pct'] > 0])
    negativos = len(highlights[highlights['retorno_pct'] <= 0])

    msg = "🏦 MERCADO HOJE\n"
    msg += f"  {len(highlights)} ativos: {positivos} em alta, {negativos} em queda\n"

    top = highlights.iloc[0]
    bottom = highlights.iloc[-1]
    most_volatile = highlights.loc[highlights['volatilidade_pct'].idxmax()]

    msg += "\n📈 DESTAQUES\n"
    msg += f"  Maior alta: {top['ticker']} {top['retorno_pct']:+.2f}% ({ticker_names.get(top['ticker'], '')})\n"
    msg += f"  Maior queda: {bottom['ticker']} {bottom['retorno_pct']:+.2f}% ({ticker_names.get(bottom['ticker'], '')})\n"
    msg += f"  Mais volátil: {most_volatile['ticker']} ({most_volatile['volatilidade_pct']:.2f}%)\n"

    msg += "\n💰 PREÇO vs MÉDIA 30d\n"
    for _, row in highlights.iterrows():
        seta = "📉" if row['dist_media_pct'] < -2 else "📈" if row['dist_media_pct'] > 2 else "➡️"
        name = ticker_names.get(row['ticker'], '')
        msg += f"  {seta} {row['ticker']} ({name}): R${row['preco']}"
        msg += f" vs R${row['avg_30d']} ({row['dist_media_pct']:+.1f}%)\n"

    msg += "\n📊 CENÁRIO MACRO\n"
    if 'selic_anual' in macro:
        msg += f"  SELIC: {macro['selic_anual']:.2f}% a.a."
        msg += " (alta → favorece renda fixa)\n" if macro['selic_anual'] > 10 else " (baixa → favorece bolsa)\n"
    if 'cambio' in macro:
        msg += f"  Dólar: R${macro['cambio']:.4f}\n"
    if 'ipca_12m' in macro:
        msg += f"  IPCA: {macro['ipca_12m']:.2f}% acum. 12m"
        msg += " (inflação alta)\n" if macro['ipca_12m'] > 4.5 else " (inflação controlada)\n"

    return msg


def send_telegram_report(date: str, engine: Engine):
    text = f"✅ Pipeline completo — {date}\n\n{format_summary(engine)}"

    response = http_requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        json={"chat_id": TELEGRAM_CHAT_ID, "text": text}
    )
    logger.info("Telegram: {} {}", response.status_code, response.text)