CREATE TABLE IF NOT EXISTS watchlist
(
    ticker        VARCHAR(20) PRIMARY KEY,
    nome          VARCHAR(100),
    adicionado_em TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS acoes
(
    "Date"          TIMESTAMP,
    "Close"         DOUBLE PRECISION,
    "High"          DOUBLE PRECISION,
    "Low"           DOUBLE PRECISION,
    "Open"          DOUBLE PRECISION,
    "Volume"        BIGINT,
    ticker          VARCHAR(20),
    retorno_diario  DOUBLE PRECISION,
    media_movel_7d  DOUBLE PRECISION,
    volatilidade_7d DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS indicadores
(
    data                DATE,
    valor               DOUBLE PRECISION,
    tipo                VARCHAR(20),
    variacao_absoluta   DOUBLE PRECISION,
    variacao_percentual DOUBLE PRECISION
);

INSERT INTO watchlist (ticker, nome)
VALUES ('PETR4.SA', 'Petrobras'),
       ('ITUB4.SA', 'Itaú'),
       ('VALE3.SA', 'Vale'),
       ('BBDC4.SA', 'Bradesco'),
       ('WEGE3.SA', 'WEG'),
       ('ABEV3.SA', 'Ambev'),
       ('RENT3.SA', 'Localiza'),
       ('B3SA3.SA', 'B3')
ON CONFLICT (ticker) DO NOTHING;