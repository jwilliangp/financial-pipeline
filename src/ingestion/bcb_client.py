import requests

from src.config import get_s3_client, BRONZE_BUCKET, get_data, INDICADORES

s3 = get_s3_client()
data_ingestao = get_data()

SERIES_BCB = {
    "selic": 11,
    "cambio": 1,
    "ipca": 433,
}

for tipo in INDICADORES:
    serie = SERIES_BCB[tipo]
    response = requests.get(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados/ultimos/20?formato=json")
    s3.put_object(
        Bucket=BRONZE_BUCKET,
        Key=f"indicadores/{tipo}/{data_ingestao}.json",
        Body=response.content.strip().decode()
    )