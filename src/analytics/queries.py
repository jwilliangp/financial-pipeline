import pandas as pd
from sqlalchemy.engine import Engine


def get_stocks_summary(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       WITH latest AS (SELECT ticker,
                                              ROUND("Close"::numeric, 2) as close_price,
                                              LAG("Close")                  OVER (PARTITION BY ticker ORDER BY "Date") as prev_close, ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY "Date" DESC) as rn
                                       FROM acoes),
                            stats AS (SELECT ticker,
                                             ROUND(MIN("Close")::numeric, 2)                  as min_30d,
                                             ROUND(MAX("Close")::numeric, 2)                  as max_30d,
                                             ROUND(AVG("Close")::numeric, 2)                  as avg_30d,
                                             ROUND((AVG(retorno_diario) * 100):: numeric, 2)  as avg_return_pct,
                                             ROUND((AVG(volatilidade_7d) * 100):: numeric, 2) as avg_volatility_pct
                                      FROM acoes
                                      WHERE "Date" >= NOW() - INTERVAL '30 days'
                       GROUP BY ticker
                           )
                       SELECT s.ticker,
                              l.close_price                                                             as preco_atual,
                              ROUND(((l.close_price - l.prev_close) / l.prev_close * 100):: numeric, 2) as var_dia_pct,
                              s.min_30d,
                              s.max_30d,
                              s.avg_30d,
                              s.avg_return_pct,
                              s.avg_volatility_pct,
                              CASE
                                  WHEN l.close_price > s.avg_30d THEN 'ACIMA DA MÉDIA'
                                  ELSE 'ABAIXO DA MÉDIA'
                                  END                                                                   as tendencia
                       FROM stats s
                                JOIN latest l ON s.ticker = l.ticker AND l.rn = 1
                       ORDER BY var_dia_pct DESC
                       """, engine)


def get_latest_indicators(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       WITH ranked AS (SELECT tipo,
                                              data,
                                              valor,
                                              variacao_percentual,
                                              ROW_NUMBER() OVER (PARTITION BY tipo ORDER BY data DESC) as rn, MIN(valor) OVER (PARTITION BY tipo) as min_periodo, MAX(valor) OVER (PARTITION BY tipo) as max_periodo, AVG(valor) OVER (PARTITION BY tipo) as avg_periodo
                                       FROM indicadores)
                       SELECT tipo,
                              data                                   as ultima_data,
                              ROUND(valor::numeric, 4)               as valor,
                              ROUND(variacao_percentual::numeric, 4) as variacao_percentual,
                              ROUND(min_periodo::numeric, 4)         as min_periodo,
                              ROUND(max_periodo::numeric, 4)         as max_periodo,
                              ROUND(avg_periodo::numeric, 4)         as avg_periodo
                       FROM ranked
                       WHERE rn = 1
                       """, engine)


def get_market_overview(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       WITH latest AS (SELECT "Date", ticker, retorno_diario
                                       FROM acoes
                                       WHERE "Date" = (SELECT MAX("Date") FROM acoes))
                       SELECT COUNT(DISTINCT ticker)                               as total_ativos,
                              ROUND(AVG(retorno_diario)::numeric * 100, 2)         as retorno_medio_pct,
                              SUM(CASE WHEN retorno_diario > 0 THEN 1 ELSE 0 END)  as ativos_positivos,
                              SUM(CASE WHEN retorno_diario <= 0 THEN 1 ELSE 0 END) as ativos_negativos
                       FROM latest
                       """, engine)


def get_macro_context(engine: Engine) -> dict:
    df = pd.read_sql("""
                     WITH latest AS (SELECT tipo,
                                            valor,
                                            ROW_NUMBER() OVER (PARTITION BY tipo ORDER BY data DESC) as rn
                                     FROM indicadores)
                     SELECT tipo, valor
                     FROM latest
                     WHERE rn = 1
                     """, engine)

    result = {}
    for _, row in df.iterrows():
        result[row['tipo']] = float(row['valor'])

    if 'selic' in result:
        result['selic_anual'] = ((1 + result['selic'] / 100) ** 252 - 1) * 100

    ipca_12m = pd.read_sql("""
                           SELECT valor
                           FROM indicadores
                           WHERE tipo = 'ipca'
                           ORDER BY data DESC LIMIT 12
                           """, engine)
    if not ipca_12m.empty:
        acum = 1
        for v in ipca_12m['valor']:
            acum *= (1 + v / 100)
        result['ipca_12m'] = (acum - 1) * 100

    return result


def get_highlights(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       WITH latest AS (SELECT ticker,
                                              ROUND("Close"::numeric, 2) as preco,
                                              retorno_diario,
                                              volatilidade_7d,
                                              media_movel_7d,
                                              ROW_NUMBER()                  OVER (PARTITION BY ticker ORDER BY "Date" DESC) as rn
                                       FROM acoes),
                            stats AS (SELECT ticker,
                                             ROUND(AVG("Close")::numeric, 2) as avg_30d
                                      FROM acoes
                                      WHERE "Date" >= NOW() - INTERVAL '30 days'
                       GROUP BY ticker
                           )
                       SELECT l.ticker,
                              l.preco,
                              ROUND((l.retorno_diario * 100):: numeric, 2)                  as retorno_pct,
                              ROUND((l.volatilidade_7d * 100):: numeric, 2)                 as volatilidade_pct,
                              s.avg_30d,
                              ROUND(((l.preco - s.avg_30d) / s.avg_30d * 100):: numeric, 2) as dist_media_pct
                       FROM latest l
                                JOIN stats s ON l.ticker = s.ticker
                       WHERE l.rn = 1
                       ORDER BY l.retorno_diario DESC
                       """, engine)


def get_stocks_timeseries(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       SELECT ticker,
                              "Date",
                              "Close",
                              media_movel_7d,
                              retorno_diario,
                              volatilidade_7d
                       FROM acoes
                       ORDER BY ticker, "Date"
                       """, engine)


def get_indicators_timeseries(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       SELECT tipo, data, valor, variacao_percentual
                       FROM indicadores
                       ORDER BY tipo, data
                       """, engine)


def get_top_returns(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       WITH ranked AS (SELECT ticker,
                                              "Date",
                                              "Close",
                                              retorno_diario,
                                              ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY retorno_diario DESC) as rank
                                       FROM acoes
                                       WHERE retorno_diario IS NOT NULL)
                       SELECT ticker, "Date", "Close", retorno_diario
                       FROM ranked
                       WHERE rank <= 3
                       """, engine)


def get_volatility_summary(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       SELECT ticker,
                              ROUND((AVG(volatilidade_7d) * 100):: numeric, 4) AS volatilidade_media,
                              ROUND((AVG(retorno_diario) * 100):: numeric, 4)  AS retorno_medio
                       FROM acoes
                       WHERE volatilidade_7d IS NOT NULL
                       GROUP BY ticker
                       ORDER BY volatilidade_media DESC
                       """, engine)


def get_selic_vs_cambio(engine: Engine) -> pd.DataFrame:
    return pd.read_sql("""
                       SELECT c.data,
                              c.valor AS cambio,
                              s.valor AS selic
                       FROM indicadores c
                                JOIN indicadores s ON c.data = s.data
                       WHERE c.tipo = 'cambio'
                         AND s.tipo = 'selic'
                       ORDER BY c.data
                       """, engine)
