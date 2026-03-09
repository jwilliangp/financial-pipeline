# Financial Data Pipeline — B3 + Banco Central

Pipeline de dados financeiros que coleta, processa e analisa dados do mercado brasileiro (ações B3, taxa SELIC e câmbio USD/BRL) seguindo arquitetura medalhão (Bronze → Silver → Gold).

## Arquitetura

```
                    ┌──────────────────┐
                    │   Fontes de Dados│
                    │  yfinance (B3)   │
                    │  API BCB (SELIC) │
                    │  API BCB (Câmbio)│
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  BRONZE (S3)     │
                    │  JSON bruto      │
                    │  Dado como veio  │
                    └────────┬─────────┘
                             │  Pydantic (validação)
                    ┌────────▼─────────┐
                    │  SILVER (S3)     │
                    │  Parquet limpo   │
                    │  Tipado/validado │
                    └────────┬─────────┘
                             │  Pandas (métricas)
                    ┌────────▼─────────┐
                    │  GOLD (S3)       │
                    │  Parquet enriq.  │
                    │  Retorno, vol.,  │
                    │  média móvel     │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  PostgreSQL      │
                    │  Tabelas SQL     │
                    │  Queries analít. │
                    └──────────────────┘

        Orquestração: Apache Airflow (DAG diária)
```

## Stack

- **Linguagem:** Python 3.12
- **Infraestrutura:** Docker, Docker Compose
- **Cloud (local):** LocalStack (S3, SQS)
- **Banco de dados:** PostgreSQL 15
- **Orquestração:** Apache Airflow 2.9
- **Validação:** Pydantic
- **Processamento:** Pandas
- **Formato analítico:** Parquet

## Estrutura do Projeto

```
├── dags/
│   └── financial_pipeline.py      # DAG Airflow
├── src/
│   ├── config.py                  # Configurações e clients
│   ├── ingestion/
│   │   ├── b3_client.py           # Ingestão ações B3 (PETR4, ITUB4, VALE3)
│   │   └── bcb_client.py          # Ingestão SELIC e câmbio USD/BRL
│   ├── models/
│   │   ├── acoes.py               # Schema Pydantic — ações
│   │   └── indicadores.py         # Schema Pydantic — indicadores
│   └── processing/
│       ├── transformer.py         # Bronze → Silver (validação + Parquet)
│       ├── aggregator.py          # Silver → Gold (métricas calculadas)
│       └── loader.py              # Gold → PostgreSQL
├── sql/
│   └── queries.sql                # Queries analíticas
├── testes/
│   ├── test_models.py
│   └── test_transformer.py
└── docker-compose.yml
```

## Pipeline

### Bronze (ingestão)
Coleta dados brutos e armazena em JSON no S3 sem nenhuma transformação.

- **Ações:** 1 ano de histórico diário via yfinance (PETR4.SA, ITUB4.SA, VALE3.SA)
- **SELIC:** últimos 20 registros da taxa diária via API BCB
- **Câmbio:** últimos 20 registros USD/BRL via API BCB

### Silver (transformação)
Valida cada registro com Pydantic, padroniza tipos e formatos, salva em Parquet.

- Rejeita registros com tipos inválidos ou datas fora do formato esperado
- Datas do BCB convertidas de `dd/mm/yyyy` para `yyyy-mm-dd`
- Adiciona campo `ticker` nas ações e `tipo` nos indicadores

### Gold (agregação)
Calcula métricas de negócio sobre os dados limpos.

**Ações:**
- Retorno diário (%)
- Média móvel 7 dias
- Volatilidade 7 dias

**Indicadores:**
- Variação absoluta diária
- Variação percentual diária

### PostgreSQL (serving)
Carrega os Parquets do Gold em tabelas SQL para análise.

## Como rodar

```bash
# 1. Subir infraestrutura
docker compose up -d

# 2. Criar buckets S3
awslocal s3 mb s3://datalake-bronze
awslocal s3 mb s3://datalake-silver
awslocal s3 mb s3://datalake-gold

# 3. Rodar pipeline manualmente
python -m src.ingestion.b3_client
python -m src.ingestion.bcb_client
python -m src.processing.transformer
python -m src.processing.aggregator
python -m src.processing.loader

# 4. Ou via Airflow
# Acessar localhost:8080 (admin/admin) e ativar a DAG financial_pipeline

# 5. Rodar testes
pytest testes/ -v
```

## Queries Analíticas

### Top 3 dias com maior retorno por ação (CTE + Window Function)
```sql
WITH ranked AS (
    SELECT ticker, "Date", "Close", retorno_diario,
           ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY retorno_diario DESC) as rank
    FROM acoes
    WHERE retorno_diario IS NOT NULL
)
SELECT ticker, "Date", "Close", retorno_diario
FROM ranked WHERE rank <= 3;
```

### Volatilidade média por ticker
```sql
SELECT ticker,
       ROUND(AVG(volatilidade_7d)::numeric, 6) AS volatilidade_media,
       ROUND(AVG(retorno_diario)::numeric, 6) AS retorno_medio
FROM acoes
WHERE volatilidade_7d IS NOT NULL
GROUP BY ticker
ORDER BY volatilidade_media DESC;
```

### Tendência: preço vs média móvel
```sql
SELECT ticker, "Date", "Close", media_movel_7d,
       CASE WHEN "Close" > media_movel_7d THEN 'ACIMA' ELSE 'ABAIXO' END AS tendencia
FROM acoes
WHERE media_movel_7d IS NOT NULL
ORDER BY ticker, "Date";
```

### Correlação câmbio vs SELIC
```sql
SELECT c.data, c.valor AS cambio, s.valor AS selic,
       c.variacao_percentual AS var_cambio,
       s.variacao_percentual AS var_selic
FROM indicadores c
JOIN indicadores s ON c.data = s.data
WHERE c.tipo = 'cambio' AND s.tipo = 'selic'
ORDER BY c.data;
```