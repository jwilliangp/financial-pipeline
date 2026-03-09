import pytest
from src.models.acoes import AcaoRecord
from src.models.indicadores import IndicadorRecord


def test_acao_record_valido():
    r = AcaoRecord(
        Date="2025-02-20T00:00:00.000Z", #
        Close=34.57,
        High=34.63,
        Low=34.40,
        Open=34.49,
        Volume=26641200,
        ticker="PETR4.SA"
    )
    assert r.ticker == "PETR4.SA"
    assert r.Volume == 26641200


def test_acao_record_invalido():
    with pytest.raises(Exception):
        AcaoRecord(
            Date="data-invalida",
            Close=34.57,
            High=34.63,
            Low=34.40,
            Open=34.49,
            Volume=26641200,
            ticker="PETR4.SA"
        )


def test_indicador_record_valido():
    r = IndicadorRecord(data="22/01/2026", valor="0.055131", tipo="selic")
    assert r.valor == 0.055131


def test_indicador_data_formato_invalido():
    with pytest.raises(Exception):
        IndicadorRecord(data="2026-01-22", valor="0.055131", tipo="selic")