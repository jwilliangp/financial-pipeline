import json
from src.config import get_s3_client, data_ingestao, SILVER_BUCKET
from src.processing.transformer import transform_acoes, transform_indicadores

s3 = get_s3_client()

def test_transform_acoes():
    transform_acoes("PETR4.SA")
    obj = s3.get_object(Bucket=SILVER_BUCKET, Key=f"acoes/PETR4.SA/{data_ingestao()}.parquet")
    assert obj["Body"].read()  # tem conteúdo

def test_transform_indicadores_selic():
    transform_indicadores("selic")
    obj = s3.get_object(Bucket=SILVER_BUCKET, Key=f"indicadores/selic/{data_ingestao()}.parquet")
    assert obj["Body"].read()

def test_transform_indicadores_cambio():
    transform_indicadores("cambio")
    obj = s3.get_object(Bucket=SILVER_BUCKET, Key=f"indicadores/cambio/{data_ingestao()}.parquet")
    assert obj["Body"].read()