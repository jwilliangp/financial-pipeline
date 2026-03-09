from datetime import datetime
from pydantic import BaseModel


class AcaoRecord(BaseModel):
    Date: datetime
    Close: float
    High: float
    Low: float
    Open: float
    Volume: int
    ticker: str