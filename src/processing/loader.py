import json
from io import BytesIO

import pandas as pd
from loguru import logger
from sqlalchemy import text

from src.config import (get_s3_client, get_engine, get_data,
                        GOLD_BUCKET,
                        INDICADORES,
                        get_sns_client, SNS_TOPIC_ARN)
from src.database.watchlist import get_watchlist
from src.reporting.telegram_report import send_telegram_report

s3 = get_s3_client()
engine = get_engine()


def load_acoes(ticker: str, data: str):
    key = f"acoes/{ticker}/{data}.parquet"
    logger.info("Loading: {}", key)

    obj = s3.get_object(Bucket=GOLD_BUCKET, Key=key)
    df = pd.read_parquet(BytesIO(obj["Body"].read()))

    with engine.begin() as conn:
        conn.execute(text(f"DELETE FROM acoes WHERE ticker = '{ticker}'"))

    df.to_sql("acoes", engine, if_exists="append", index=False)


def load_indicadores(tipo: str, data: str):
    obj = s3.get_object(Bucket=GOLD_BUCKET, Key=f"indicadores/{tipo}/{data}.parquet")
    df = pd.read_parquet(BytesIO(obj["Body"].read()))

    with engine.begin() as conn:
        conn.execute(text(f"DELETE FROM indicadores WHERE tipo = '{tipo}'"))

    df.to_sql("indicadores", engine, if_exists="append", index=False)


if __name__ == "__main__":
    sns = get_sns_client()
    data = get_data()
    tickers = get_watchlist(engine)

    for t in tickers:
        load_acoes(t, data)
        logger.info("Postgres OK: {}", t)

    for i in INDICADORES:
        load_indicadores(i, data)
        logger.info("Postgres OK: {}", i)

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Message=json.dumps({
            "status": "sucesso",
            "data": data,
            "tickers": tickers,
            "indicadores": INDICADORES
        }),
        Subject="Pipeline financeiro completo"
    )
    logger.info("SNS: notificação enviada")

    send_telegram_report(data, engine)
