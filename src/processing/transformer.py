import json
import json as json_lib
from io import BytesIO

import pandas as pd
from loguru import logger
from pandas import DataFrame

from src.config import (get_s3_client, get_sqs_client,
                        SILVER_BUCKET, BRONZE_BUCKET,
                        get_data,
                        INDICADORES,
                        DLQ_URL, get_engine)
from src.database.watchlist import get_watchlist
from src.models.acoes import AcaoRecord
from src.models.indicadores import IndicadorRecord

s3 = get_s3_client()
data_ingestao = get_data()
sqs = get_sqs_client()
engine = get_engine()
tickers = get_watchlist(engine)


def transform_acoes(ticker: str):
    obj = s3.get_object(Bucket=BRONZE_BUCKET, Key=f"acoes/{ticker}/{data_ingestao}.json")
    raw: dict = json.loads(obj["Body"].read())

    registros = []
    for r in raw:
        try:
            registros.append(AcaoRecord(**r, ticker=ticker))
        except Exception as e:
            sqs.send_message(
                QueueUrl=DLQ_URL,
                MessageBody=json_lib.dumps({
                    "registro": r,
                    "erro": str(e),
                    "origem": f"acoes/{ticker}"
                })
            )
            logger.warning("Registro rejeitado em acoes/{}: {}", ticker, e)
    df: DataFrame = pd.DataFrame([r.model_dump() for r in registros])

    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    s3.put_object(
        Bucket=SILVER_BUCKET,
        Key=f"acoes/{ticker}/{data_ingestao}.parquet",
        Body=buffer.getvalue()
    )


def transform_indicadores(tipo: str):
    obj = s3.get_object(Bucket=BRONZE_BUCKET, Key=f"indicadores/{tipo}/{data_ingestao}.json")
    raw: dict = json.loads(obj["Body"].read())

    registros = []
    for r in raw:
        try:
            registros.append(IndicadorRecord(**r, tipo=tipo))
        except Exception as e:
            sqs.send_message(
                QueueUrl=DLQ_URL,
                MessageBody=json_lib.dumps({
                    "registro": r,
                    "erro": str(e),
                    "origem": f"indicadores/{tipo}"
                })
            )
            logger.warning("DLQ: registro rejeitado em acoes/{}", tipo)

    df: DataFrame = pd.DataFrame([r.model_dump() for r in registros])

    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    s3.put_object(
        Bucket=SILVER_BUCKET,
        Key=f"indicadores/{tipo}/{data_ingestao}.parquet",
        Body=buffer.getvalue()
    )


if __name__ == "__main__":
    for t in tickers:
        transform_acoes(t)
        logger.info("SILVER OK: {}", t)

    for i in INDICADORES:
        transform_indicadores(i)
        logger.info("SILVER OK: {}", i)
