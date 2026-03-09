import yfinance as yf
from src.config import get_s3_client, get_engine, BRONZE_BUCKET, get_data
from src.database.watchlist import get_watchlist

s3 = get_s3_client()
engine = get_engine()
data_ingestao = get_data()

tickers = get_watchlist(engine)

for ticker in tickers:
    data = yf.download(ticker, period="1y").reset_index()
    data.columns = data.columns.droplevel(1)
    json_output = data.to_json(orient="records", date_format="iso")
    s3.put_object(
        Bucket=BRONZE_BUCKET,
        Key=f"acoes/{ticker}/{data_ingestao}.json",
        Body=json_output
    )