from datetime import datetime
from fastapi import APIRouter, Request, HTTPException
from bson import ObjectId
from typing import List, Optional, Literal
from models.itens import Itens, Avaliacao
from typing import List, Optional
import re

router = APIRouter(prefix="", tags=["Itens","Avaliacao"])

def serialize(doc: dict) -> dict:
    doc["_id"] = str(doc["_id"])
    return doc

def ensure_object_id(id_str: str) -> ObjectId:
    if not ObjectId.is_valid(id_str):
        raise HTTPException(status_code=400, detail=f"Invalid ID format. It is like {id_str}")
    return ObjectId(id_str)


@router.get("/")
async def get_all_itens(request: Request):
    collection = request.app.db.itens
    itens = list(collection.find())
    itens = [serialize(i) for i in itens]
    return {"itens": itens}


@router.post("/")
async def create_item(item: Itens, request: Request):
    collection = request.app.db.itens
    result = collection.insert_one(item.model_dump())
    return {"inserted_id": str(result.inserted_id)}


@router.get("/{item_id}")
async def get_item_by_id(item_id: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    doc = collection.find_one({"_id": _id})
    if not doc:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize(doc)


@router.put("/{item_id}")
async def update_item(item_id: str, item: Itens, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    result = collection.update_one({"_id": _id}, {"$set": item.model_dump()})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Item not found or no changes applied")
    return {"updated_count": result.modified_count}


@router.delete("/{item_id}")
async def delete_item(item_id: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    result = collection.delete_one({"_id": _id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": f"Item successfully deleted {item_id}"}


@router.get("/name/{name}")
async def get_item_by_name(name: str, request: Request):
    collection = request.app.db.itens
    cursor = collection.find({"name": {"$regex": f"^{re.escape(name)}$", "$options": "i"}})
    return {"itens": [serialize(d) for d in cursor]}


@router.get("/category/{category}")
async def get_item_by_category(category: str, request: Request):
    collection = request.app.db.itens
    cursor = collection.find({"categoria": {"$in": [category]}})
    return {"itens": [serialize(d) for d in cursor]}


@router.get("/brand/{brand}")
async def get_item_by_brand(brand: str, request: Request):
    collection = request.app.db.itens
    cursor = collection.find({"brand": {"$regex": f"^{re.escape(brand)}$", "$options": "i"}})
    return {"itens": [serialize(d) for d in cursor]}


@router.get("/value/{value}")
async def get_item_by_value(value: float, operation_mode:str, request: Request):
    collection = request.app.db.itens
    if operation_mode not in ["e", "gt", "gte", "lt", "lte"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid operation mode."
        )
    else:
        op_map = {
            "e": value,
            "gt": {"$gt": value},
            "gte": {"$gte": value},
            "lt": {"$lt": value},
            "lte": {"$lte": value},
        }
        cursor = collection.find({"valor": op_map[operation_mode]})
        return {"itens": [serialize(d) for d in cursor]}


@router.get("/quantity/{quantity}")
async def get_item_by_quantity(quantity: int, operation_mode:str, request: Request):
    collection = request.app.db.itens
    if operation_mode not in ["e", "gt", "gte", "lt", "lte"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid operation mode."
        )
    else:
        op_map = {
            "e": quantity,
            "gt": {"$gt": quantity},
            "gte": {"$gte": quantity},
            "lt": {"$lt": quantity},
            "lte": {"$lte": quantity},
        }
        cursor = collection.find({"quantidade_estoque": op_map[operation_mode]})
        return {"itens": [serialize(d) for d in cursor]}


@router.get("/get_quantity/{item_id}")
async def get_item_quantity(item_id: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    item = collection.find_one({"_id": _id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found.")
    return {
        "quantidade_estoque": item.get("quantidade_estoque")
    }


@router.get("/get_items_reviews/{item_id}")
async def get_items_review(item_id: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    item = collection.find_one({"_id": _id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found.")
    return {
        "reviews": item.get("avaliacoes", [])
    }


@router.get("/get_average_grade/{item_id}")
async def get_items_grade(item_id: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)

    pipeline = [
        {"$match": {"_id": _id}},
        {"$unwind": "$avaliacoes"},
        {"$group": {"_id": None, "average_grade": {"$avg": "$avaliacoes.nota"}}}
    ]

    res = list(collection.aggregate(pipeline))
    if not res:
        return {"average_grade": None}
    return {"average_grade": res[0]["average_grade"]}


@router.patch("/stock/{item_id}")
async def change_stock(item_id: str, delta: int, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    res = collection.update_one({"_id": _id}, {"$inc": {"quantidade_estoque": delta}})
    if res.matched_count == 0:
        raise HTTPException(404, "Item not found")
    doc = collection.find_one({"_id": _id})
    return {"item_id": item_id, "quantidade_estoque": doc.get("quantidade_estoque", 0)}


@router.post("/bulk")
async def bulk_insert(items: List[Itens], request: Request):
    collection = request.app.db.itens
    payload = [i.model_dump() for i in items]
    res = collection.insert_many(payload)
    return {"inserted_ids": [str(_id) for _id in res.inserted_ids]}


@router.post("/reviews/{item_id}")
async def add_review(item_id: str, review: Avaliacao, request: Request):
    if review.nota > 5:
        raise HTTPException(status_code=400, detail="Nota must be at most 5.")
    if review.nota < 0:
        raise HTTPException(status_code=400, detail="Nota must be a positive number.")

    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    res = collection.update_one({"_id": _id}, {"$push": {"avaliacoes": review.model_dump()}})
    if res.matched_count == 0:
        raise HTTPException(404, "Item not found")
    return {"ok": True}


@router.delete("/reviews/{item_id}")
async def delete_review(
    item_id: str,
    usuario: str,
    data: datetime,
    request: Request,
):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    res = collection.update_one(
        {"_id": _id},
        {"$pull": {"avaliacoes": {"usuario": usuario, "data": data}}},
    )
    if res.matched_count == 0:
        raise HTTPException(404, "Item not found")
    return {"deleted_count": res.modified_count}


@router.get("/reviews/{item_id}/by_user")
async def get_reviews_by_user(item_id: str, usuario: str, request: Request):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    pipeline = [
        {"$match": {"_id": _id}},
        {"$project": {
            "avaliacoes": {
                "$filter": {
                    "input": "$avaliacoes",
                    "as": "rv",
                    "cond": {"$eq": ["$$rv.usuario", usuario]}
                }
            }
        }},
    ]
    docs = list(collection.aggregate(pipeline))
    if not docs:
        raise HTTPException(404, "Item not found")
    reviews = docs[0].get("avaliacoes", []) or []
    return {"reviews": reviews}


@router.get("/reviews/{item_id}/latest")
async def get_latest_reviews(item_id: str,  request: Request, limit: int = 5):
    collection = request.app.db.itens
    _id = ensure_object_id(item_id)
    pipeline = [
        {"$match": {"_id": _id}},
        {"$unwind": "$avaliacoes"},
        {"$sort": {"avaliacoes.data": -1}},
        {"$limit": max(1, limit)},
        {"$replaceRoot": {"newRoot": "$avaliacoes"}},
    ]
    reviews = list(collection.aggregate(pipeline))
    return {"reviews": reviews}


@router.get("/ranking/best")
async def best_rated_items(request: Request, limit: int = 10, min_reviews: int = 1):
    collection = request.app.db.itens
    pipeline = [
        {"$addFields": {
            "avg_nota": {"$avg": "$avaliacoes.nota"},
            "num_reviews": {"$size": {"$ifNull": ["$avaliacoes", []]}}
        }},
        {"$match": {"num_reviews": {"$gte": max(0, min_reviews)}}},
        {"$sort": {"avg_nota": -1}},
        {"$limit": max(1, limit)},
    ]
    docs = list(collection.aggregate(pipeline))
    return {"itens": [serialize(d) for d in docs]}


@router.get("/ranking/worst")
async def worst_rated_items(request: Request, limit: int = 10, min_reviews: int = 1):
    collection = request.app.db.itens
    pipeline = [
        {"$addFields": {
            "avg_nota": {"$avg": "$avaliacoes.nota"},
            "num_reviews": {"$size": {"$ifNull": ["$avaliacoes", []]}}
        }},
        {"$match": {"num_reviews": {"$gte": max(0, min_reviews)}}},
        {"$sort": {"avg_nota": 1}},
        {"$limit": max(1, limit)},
    ]
    docs = list(collection.aggregate(pipeline))
    return {"itens": [serialize(d) for d in docs]}
