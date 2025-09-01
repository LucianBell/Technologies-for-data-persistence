from fastapi import APIRouter, Request
from models.series import Serie
from bson import ObjectId
from typing import List

router = APIRouter(prefix="", tags=['series'])

# Rota para buscar todas as séries cadastradas
@router.get("/")
async def buscar_todas_series(request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries e converte o resultado para uma lista
 series = list(collection.find())
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series }
         
# Rota para inserir uma nova série
@router.post("/")
async def criar_serie(serie: Serie, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Insere a série recebida no banco
 resultado = collection.insert_one(serie.model_dump())
 # Retorna apenas o id gerado
 return str(resultado.inserted_id)

# Rota para atualizar uma série existente
@router.put("/{serie_id}")
async def atualizar_serie(serie_id: str, serie: Serie, request: Request):
 # Obtém a coleção 'series' do banco de dados
 series_collection = request.app.db.series
 # Converte o id recebido para o tipo ObjectId do MongoDB
 _serie_id = ObjectId(serie_id)
 # Atualiza a série com os novos dados
 result = series_collection.update_one({"_id": _serie_id}, {"$set": serie.model_dump()})
 # Retorna quantas séries foram atualizadas (normalmente 1 ou 0)
 return {"series_atualizadas": result.modified_count}

# Rota para deletar uma série existente
@router.delete("/{serie_id}")
async def deletar_serie(serie_id: str, request: Request):
 # Obtém a coleção 'series' do banco de dados
 series_collection = request.app.db.series
 # Converte o id recebido para o tipo ObjectId do MongoDB
 _serie_id = ObjectId(serie_id)
 # Deleta a série com o id informado
 result = series_collection.delete_one({"_id": _serie_id})
 # Retorna mensagem informando o id deletado
 return {"mensagem": f"Série deletada com sucesso {serie_id}"}


# Rota para buscar séries por personagem
@router.get("/personagens")
async def buscar_series_por_personagem(personagem: str, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries onde o personagem está presente no array de personagens
 series = list(collection.find({"personagens": {"$in": [personagem]}}))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

# Rota para buscar séries pelo ano de lançamento
@router.get("/ano/{ano}")
async def buscar_series_por_ano(ano: int, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries que possuem o ano informado
 series = list(collection.find({"ano_lancamento": ano }))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

# Rota para inserir ou atualizar várias séries (upsert em lote)
@router.post("/upsert")
async def upsert_varias_series(series: List[Serie], request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Lista para armazenar os ids das séries processadas
 ids = []
 # Para cada série recebida
 for serie in series:
    # Monta o filtro para buscar pelo nome e ano de lançamento
    filtro = {"nome": serie.nome, "ano_lancamento": serie.ano_lancamento}
    # Executa o upsert (atualiza se existir, insere se não existir)
    resultado = collection.update_one(
    filtro,
    {"$set": serie.model_dump()},
    upsert=True
    )
    # Se inseriu novo, pega o id gerado; se atualizou, pega o id existente
    if resultado.upserted_id:
        ids.append(str(resultado.upserted_id))
    else:
        doc = collection.find_one(filtro)
        ids.append(str(doc["_id"]))
 # Retorna os ids das séries inseridas/atualizadas
 return {"ids": ids}

## Aplicando operadores requisitados pro trabalho
## gt
@router.get("/ano_depois_de")
async def buscar_series_depois_de_X_ano(ano: int, request: Request):
  collection = request.app.db.series
  series = list(collection.find({"ano_lancamento": {"$gt": ano}}))
  for serie in series:
    serie["_id"] = str(serie["_id"])

  return {"series": series}

## gte
@router.get("/ano_a_partir_de")
async def buscar_series_depois_de_X_ano(ano: int, request: Request):
  collection = request.app.db.series
  series = list(collection.find({"ano_lancamento": {"$gte": ano}}))
  for serie in series:
    serie["_id"] = str(serie["_id"])

  return {"series": series}

## lt
@router.get("/avaliacao_menor_que")
async def buscar_series_avaliada_menor_que(avaliacao: float, request: Request):
  collection = request.app.db.series
  series = list(collection.find({"avaliacao": {"$lt": avaliacao}}))
  for serie in series:
    serie["_id"] = str(serie["_id"])

  return {"series": series}


## lte
@router.get("/avaliacao_menor_igual_que")
async def buscar_series_avaliada_menor_que(avaliacao: float, request: Request):
  collection = request.app.db.series
  series = list(collection.find({"avaliacao": {"$lte": avaliacao}}))
  for serie in series:
    serie["_id"] = str(serie["_id"])

  return {"series": series}

## ne
@router.get("/plataforma_menos")
async def buscar_series_plataforma_menos(plataforma: str, request: Request):
  collection = request.app.db.series
  series = list(collection.find({"plataforma": {"$ne": plataforma}}))
  for serie in series:
    serie["_id"] = str(serie["_id"])

  return {"series": series}

## nin
@router.get("/personagens")
async def buscar_series_por_personagem(personagem: str, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries onde o personagem está presente no array de personagens
 series = list(collection.find({"personagens": {"$nin": [personagem]}}))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

## and (com in e gte)
@router.get("/personagens_e_ano")
async def buscar_series_por_personagem_e_ano(personagem: str, ano: int, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries onde o personagem está presente no array de personagens
 series = list(collection.find({
        "$and": [
            {"personagens": {"$in": [personagem]}},
            {"ano_lancamento": {"$gte": ano}}
        ]
    }))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

## or
@router.get("/ano_ou_avaliacao")
async def buscar_series_por_ano_ou_avaliacao(avaliacao: float, ano: int, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries onde o personagem está presente no array de personagens
 series = list(collection.find({
        "$or": [
            {"avaliacao": {"$gte": avaliacao}},
            {"ano_lancamento": {"$gte": ano}}
        ]
    }))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

## not - não ser exclusivo
@router.get("/eh_exclusivo_ou_nao")
async def eh_exclusivo_ou_nao(exclusivo:bool, request: Request):
 # Obtém a coleção 'series' do banco de dados
 collection = request.app.db.series
 # Busca todas as séries onde o personagem está presente no array de personagens
 if exclusivo:  
    series = list(collection.find({"$exclusivo": True}))
 else:
   series = list(collection.find({"$not": {"$exclusivo": True}}))
 for serie in series:
    serie["_id"] = str(serie["_id"])
 # Retorna as séries encontradas
 return {"series": series}

## inc

## push 
@router.post("/adicionar_personagem")
async def adicionar_personagem(id_serie: str, personagem: str, request: Request):
    # Obtém a coleção 'series' do banco de dados
    collection = request.app.db.series

    # Atualiza a série específica adicionando o personagem ao array
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$push": {"personagens": personagem}}
    )

    # Verifica se a atualização foi bem-sucedida
    if resultado.modified_count == 1:
        return {"mensagem": f"Personagem '{personagem}' adicionado com sucesso."}
    else:
        return {"mensagem": "Série não encontrada ou personagem já existente."} 

## pull
@router.post("/remover_personagem")
async def remover_personagem(id_serie: str, personagem: str, request: Request):
    # Obtém a coleção 'series' do banco de dados
    collection = request.app.db.series

    # Atualiza a série específica removendo o personagem do array
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$pull": {"personagens": personagem}}
    )

    # Verifica se a atualização foi bem-sucedida
    if resultado.modified_count == 1:
        return {"mensagem": f"Personagem '{personagem}' removido com sucesso."}
    else:
        return {"mensagem": "Série não encontrada ou personagem não estava na lista."}
    
@router.post("/atualizar_ou_inserir_personagens")
async def upsert_personagens(id_serie: str, personagens: list[str], request: Request):
    # Obtém a coleção 'series' do banco de dados
    collection = request.app.db.series

    # Atualiza (ou insere) a lista de personagens da série
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$set": {"personagens": personagens}},
        upsert=True
    )

    if resultado.matched_count == 1:
        return {"mensagem": "Lista de personagens atualizada com sucesso."}
    elif resultado.upserted_id:
        return {
            "mensagem": "Série não encontrada. Nova série criada com a lista de personagens.",
            "id_criado": str(resultado.upserted_id)
        }
    else:
        return {"mensagem": "Nenhuma modificação feita."}


# # Rota para buscar séries pelo ano de lançamento
# @router.get("/ano/{ano}")
# async def buscar_series_por_ano(ano: int, request: Request):
#  # Obtém a coleção 'series' do banco de dados
#  collection = request.app.db.series
#  # Busca todas as séries que possuem o ano informado
#  series = list(collection.find({"ano_lancamento": ano }))
#  for serie in series:
#     serie["_id"] = str(serie["_id"])
#  # Retorna as séries encontradas
#  return {"series": series}