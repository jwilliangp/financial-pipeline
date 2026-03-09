import yfinance as yf
from loguru import logger
from sqlalchemy import text
from sqlalchemy.engine import Engine


def get_watchlist(engine: Engine) -> list[str]:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT ticker FROM watchlist ORDER BY ticker"))
        return [row[0] for row in result]


def get_watchlist_with_names(engine: Engine) -> list[dict]:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT ticker, nome FROM watchlist ORDER BY ticker"))
        return [{"ticker": row[0], "nome": row[1]} for row in result]


def add_ticker(engine: Engine, ticker: str, nome: str = "") -> bool:
    ticker_fmt = ticker.upper()
    if not ticker_fmt.endswith(".SA"):
        ticker_fmt += ".SA"

    try:
        info = yf.Ticker(ticker_fmt)
        hist = info.history(period="5d")
        if hist.empty:
            return False
        if not nome:
            nome = info.info.get("shortName", ticker_fmt)
    except Exception:
        return False

    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO watchlist (ticker, nome) VALUES (:ticker, :nome) ON CONFLICT (ticker) DO NOTHING"),
            {"ticker": ticker_fmt, "nome": nome}
        )
    logger.info("Watchlist: adicionado {} ({})", ticker_fmt, nome)
    return True


def remove_ticker(engine: Engine, ticker: str) -> bool:
    ticker_fmt = ticker.upper()
    if not ticker_fmt.endswith(".SA"):
        ticker_fmt += ".SA"

    with engine.begin() as conn:
        result = conn.execute(
            text("DELETE FROM watchlist WHERE ticker = :ticker"),
            {"ticker": ticker_fmt}
        )
    removed = result.rowcount > 0
    if removed:
        logger.info("Watchlist: removido {}", ticker_fmt)
    return removed
