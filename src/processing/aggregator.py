from io import BytesIO

import pandas as pd
from loguru import logger

from src.config import get_s3_client, SILVER_BUCKET, GOLD_BUCKET, get_data, INDICADORES, get_engine
from src.database.watchlist import get_watchlist

s3 = get_s3_client()
data = get_data()
engine = get_engine()


def aggregate_acoes(ticker: str):
    obj = s3.get_object(Bucket=SILVER_BUCKET, Key=f"acoes/{ticker}/{data}.parquet")
    df: pd.DataFrame = pd.read_parquet(BytesIO(obj["Body"].read()))

    df["retorno_diario"] = df["Close"].pct_change()
    df["media_movel_7d"] = df["Close"].rolling(7).mean()
    df["volatilidade_7d"] = df["retorno_diario"].rolling(7).std()

    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    s3.put_object(Bucket=GOLD_BUCKET, Key=f"acoes/{ticker}/{data}.parquet", Body=buffer.getvalue())


def aggregate_indicadores(tipo):
    obj = s3.get_object(Bucket=SILVER_BUCKET, Key=f"indicadores/{tipo}/{data}.parquet")
    df: pd.DataFrame = pd.read_parquet(BytesIO(obj["Body"].read()))

    df["variacao_absoluta"] = df["valor"].diff()
    df["variacao_percentual"] = df["valor"].pct_change()

    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    s3.put_object(Bucket=GOLD_BUCKET, Key=f"indicadores/{tipo}/{data}.parquet", Body=buffer.getvalue())


if __name__ == "__main__":
    tickers = get_watchlist(engine)
    for t in tickers:
        aggregate_acoes(t)
        logger.info("GOLD OK: {}", t)
    for i in INDICADORES:
        aggregate_indicadores(i)
        logger.info("GOLD OK: {}", i)
