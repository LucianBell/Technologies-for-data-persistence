from pydantic import BaseModel, Field
from typing import Optional, List

class Serie(BaseModel):
 nome: str
 plataforma: str
 personagens: List[str] # lista de personagens
 ano_lancamento: int = Field(gt=0) # ano de lançamento deve numero e maior que 0
 avaliacao: Optional[float] = None # avaliação da série pode nao ser enviada se nao vier seta como None(null em python)
 exclusivo: Optional[bool] = None # exclusivo pode nao ser enviada se nao vier seta como None(null em python)
