from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime

class Avaliacao(BaseModel):
    usuario: str
    nota: float
    comentario: str
    data: datetime

    @field_validator("nota")
    @classmethod
    def validate_nota(cls, v):
        if v < 0 or v > 5:
            raise ValueError("Nota must be between 0 and 5.")
        if (v * 2) % 1 != 0:
            raise ValueError("Nota must be in intervals of 0.5 (e.g., 0, 0.5, 1, 1.5, ... 5).")
        return v

class Itens(BaseModel):
    nome_item: str
    categoria: List[str]
    marca_fabricante: str
    valor: float
    quantidade_estoque: int
    avaliacoes: List[Avaliacao]
