from datetime import datetime as dt

from pydantic import BaseModel, field_validator


class IndicadorRecord(BaseModel):
    data: str
    valor: float
    tipo: str

    @field_validator("data")
    @classmethod
    def date_validation(cls, v) -> str:
        parsed = dt.strptime(v, "%d/%m/%Y")
        return parsed.strftime("%Y-%m-%d")