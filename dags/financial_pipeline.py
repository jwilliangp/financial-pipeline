
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "will",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="financial_pipeline",
    default_args=default_args,
    description="Pipeline dados financeiros B3 + BCB",
    schedule_interval="@daily",
    start_date=datetime(2026, 2, 21),
    catchup=False,
) as dag:

    ingest_acoes = BashOperator(
        task_id="ingest_acoes",
        bash_command="cd /opt/airflow && python -m src.ingestion.b3_client",
    )

    ingest_indicadores = BashOperator(
        task_id="ingest_indicadores",
        bash_command="cd /opt/airflow && python -m src.ingestion.bcb_client",
    )

    transform = BashOperator(
        task_id="transform",
        bash_command="cd /opt/airflow && python -m src.processing.transformer",
    )

    aggregate = BashOperator(
        task_id="aggregate",
        bash_command="cd /opt/airflow && python -m src.processing.aggregator",
    )

    load = BashOperator(
        task_id="load",
        bash_command="cd /opt/airflow && python -m src.processing.loader",
    )

    [ingest_acoes, ingest_indicadores] >> transform >> aggregate >> load