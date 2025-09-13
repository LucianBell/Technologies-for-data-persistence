from fastapi import APIRouter, Request, Body
from models.series import Serie
from bson import ObjectId
from typing import List

router = APIRouter(prefix="", tags=['series'])

## GET - Buscar todas as séries
@router.get("/")
async def buscar_todas_series(request: Request):
    collection = request.app.db.series
    series = list(collection.find())
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series }

## POST - Criar nova série
@router.post("/")
async def criar_serie(serie: Serie, request: Request):
    collection = request.app.db.series
    resultado = collection.insert_one(serie.model_dump())
    return str(resultado.inserted_id)

## PUT - Atualizar série por ID
@router.put("/{serie_id}")
async def atualizar_serie(serie_id: str, serie: Serie, request: Request):
    series_collection = request.app.db.series
    _serie_id = ObjectId(serie_id)
    result = series_collection.update_one({"_id": _serie_id}, {"$set": serie.model_dump()})
    return {"series_atualizadas": result.modified_count}

## DELETE - Deletar série por ID
@router.delete("/{serie_id}")
async def deletar_serie(serie_id: str, request: Request):
    series_collection = request.app.db.series
    _serie_id = ObjectId(serie_id)
    result = series_collection.delete_one({"_id": _serie_id})
    return {"mensagem": f"Série deletada com sucesso {serie_id}"}

## GET - Buscar séries por personagem (com $in)
@router.get("/personagens")
async def buscar_series_por_personagem(personagem: str, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"personagens": {"$in": [personagem]}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## GET - Buscar séries por ano de lançamento
@router.get("/ano/{ano}")
async def buscar_series_por_ano(ano: int, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"ano_lancamento": ano }))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## POST - Upsert em lote (atualizar ou inserir várias séries)
@router.post("/upsert")
async def upsert_varias_series(series: List[Serie], request: Request):
    collection = request.app.db.series
    ids = []
    for serie in series:
        filtro = {"nome": serie.nome, "ano_lancamento": serie.ano_lancamento}
        resultado = collection.update_one(
            filtro,
            {"$set": serie.model_dump()},
            upsert=True
        )
        if resultado.upserted_id:
            ids.append(str(resultado.upserted_id))
        else:
            doc = collection.find_one(filtro)
            ids.append(str(doc["_id"]))
    return {"ids": ids}


## -------- Operadores MongoDB --------

## $gt - Ano maior que X
@router.get("/ano_depois_de")
async def buscar_series_depois_de_X_ano(ano: int, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"ano_lancamento": {"$gt": ano}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $gte - Ano maior ou igual a X
@router.get("/ano_a_partir_de")
async def buscar_series_a_partir_de_X_ano(ano: int, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"ano_lancamento": {"$gte": ano}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $lt - Avaliação menor que X
@router.get("/avaliacao_menor_que")
async def buscar_series_avaliada_menor_que(avaliacao: float, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"avaliacao": {"$lt": avaliacao}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $lte - Avaliação menor ou igual a X
@router.get("/avaliacao_menor_igual_que")
async def buscar_series_avaliada_menor_igual_que(avaliacao: float, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"avaliacao": {"$lte": avaliacao}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $ne - Plataforma diferente de X
@router.get("/plataforma_diferente")
async def buscar_series_plataforma_diferente(plataforma: str, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"plataforma": {"$ne": plataforma}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $in - Personagem na lista
@router.get("/personagens_in")
async def buscar_series_por_personagem_in(personagem: str, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"personagens": {"$in": [personagem]}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $nin - Personagem não na lista
@router.get("/personagens_nao_contem")
async def buscar_series_personagem_nin(personagem: str, request: Request):
    collection = request.app.db.series
    series = list(collection.find({"personagens": {"$nin": [personagem]}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $and - Personagem presente E ano >= X
@router.get("/personagens_e_ano")
async def buscar_series_por_personagem_e_ano(personagem: str, ano: int, request: Request):
    collection = request.app.db.series
    series = list(collection.find({
        "$and": [
            {"personagens": {"$in": [personagem]}},
            {"ano_lancamento": {"$gte": ano}}
        ]
    }))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $or - Ano >= X OU avaliação >= Y
@router.get("/ano_ou_avaliacao")
async def buscar_series_por_ano_ou_avaliacao(avaliacao: float, ano: int, request: Request):
    collection = request.app.db.series
    series = list(collection.find({
        "$or": [
            {"avaliacao": {"$gte": avaliacao}},
            {"ano_lancamento": {"$gte": ano}}
        ]
    }))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $not - Não ser exclusivo
@router.get("/eh_exclusivo_ou_nao")
async def eh_exclusivo_ou_nao(exclusivo: bool, request: Request):
    collection = request.app.db.series
    if exclusivo:  
        series = list(collection.find({"exclusivo": True}))
    else:
        series = list(collection.find({"exclusivo": {"$not": {"$eq": True}}}))
    for serie in series:
        serie["_id"] = str(serie["_id"])
    return {"series": series}

## $inc - Incrementar ano de lançamento
@router.put("/aumenta_ano/{id_serie}")
                                                        # Body vindo do FastAPI para indicar que param. vem do body da requisição
                                                        # os ... significam que o campo é obrigatório no corpo
async def aumentar_ano(id_serie: str, request: Request, qtd_anos: int = Body(...)):
    print(qtd_anos)
    collection = request.app.db.series
    _serie_id = ObjectId(id_serie)

    result = collection.update_one(
        {"_id": _serie_id},
        {"$inc": {"ano_lancamento": qtd_anos}}
    )

    return {"serie_atualizada": result.modified_count}

## $push - Adicionar personagem
@router.post("/adicionar_personagem")
async def adicionar_personagem(id_serie: str, personagem: str, request: Request):
    collection = request.app.db.series
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$push": {"personagens": personagem}}
    )
    
    return {"mensagem": f"Personagem '{personagem}' adicionado com sucesso."}

## $pull - Remover personagem
@router.post("/remover_personagem")
async def remover_personagem(id_serie: str, personagem: str, request: Request):
    collection = request.app.db.series
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$pull": {"personagens": personagem}}
    )
    
    return {"mensagem": f"Personagem '{personagem}' removido com sucesso."}

## UPSERT - Atualizar ou inserir lista de personagens
@router.post("/atualizar_ou_inserir_personagens")
async def upsert_personagens(id_serie: str, personagens: list[str], request: Request):
    collection = request.app.db.series
    resultado = collection.update_one(
        {"_id": ObjectId(id_serie)},
        {"$set": {"personagens": personagens}},
        upsert=True
    )

    # Tratando a mensagem de saída (se não fica complicado entender o que foi feito e qual o id):
    if resultado.matched_count == 1:
        return {"mensagem": "Lista de personagens atualizada com sucesso."}
    elif resultado.upserted_id:
        return {
            "mensagem": "Série não encontrada. Nova série criada com a lista de personagens.",
            "id_criado": str(resultado.upserted_id)
        }
