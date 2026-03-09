import os
import sys
from datetime import datetime
import logging
import boto3
from sqlalchemy import create_engine

TICKERS = [
    "PETR4.SA",   # Petrobras
    "ITUB4.SA",   # Itaú
    "VALE3.SA",   # Vale
    "BBDC4.SA",   # Bradesco
    "WEGE3.SA",   # WEG
    "ABEV3.SA",   # Ambev
    "RENT3.SA",   # Localiza
    "B3SA3.SA",   # B3]
]
INDICADORES = ["selic", "cambio", "ipca"]

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localstack:4566")
DLQ_URL = os.getenv("DLQ_URL", "http://localstack:4566/000000000000/dlq-validacao")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:000000000000:pipeline-status")
POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@localhost:5432/db")

BRONZE_BUCKET = "datalake-bronze"
SILVER_BUCKET = "datalake-silver"
GOLD_BUCKET = "datalake-gold"

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )


def get_sqs_client():
    return boto3.client(
        "sqs",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )


def get_sns_client():
    return boto3.client(
        "sns",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )


def data_ingestao() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def get_engine():
    return create_engine(POSTGRES_URL)


def get_data(default=None):
    if len(sys.argv) > 1:
        return sys.argv[1]
    return default or datetime.now().strftime("%Y-%m-%d")