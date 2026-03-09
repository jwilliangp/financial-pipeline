-- top 3 dias com maior retorno por ação
WITH ranked AS (
    SELECT ticker,
           "Date",
           "Close",
           retorno_diario,
           ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY retorno_diario DESC) as rank
    FROM acoes
    WHERE retorno_diario IS NOT NULL
)
SELECT ticker, "Date", "Close", retorno_diario
FROM ranked
WHERE rank <= 3;

-- preço vs média móvel
SELECT ticker,
       "Date",
       "Close",
       media_movel_7d,
       CASE
           WHEN "Close" > media_movel_7d THEN 'ACIMA'
           ELSE 'ABAIXO'
       END AS tendencia
FROM acoes
WHERE media_movel_7d IS NOT NULL
ORDER BY ticker, "Date";

-- volatilidade média por ticker
SELECT ticker,
       ROUND(AVG(volatilidade_7d)::numeric, 6) AS volatilidade_media,
       ROUND(AVG(retorno_diario)::numeric, 6) AS retorno_medio
FROM acoes
WHERE volatilidade_7d IS NOT NULL
GROUP BY ticker
ORDER BY volatilidade_media DESC;

-- correlação câmbio vs SELIC
SELECT c.data,
       c.valor AS cambio,
       s.valor AS selic,
       c.variacao_percentual AS var_cambio,
       s.variacao_percentual AS var_selic
FROM indicadores c
JOIN indicadores s ON c.data = s.data
WHERE c.tipo = 'cambio' AND s.tipo = 'selic'
ORDER BY c.data;