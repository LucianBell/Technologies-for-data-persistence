from pydantic import BaseModel, Field
from typing import Optional, List

class Band(BaseModel):
    name: str
    genre: str
    origin_city: str
    country: str
    metal_god: bool
    membros_atuais: List[str]
    anoFormacao: int = Field(gt=0)