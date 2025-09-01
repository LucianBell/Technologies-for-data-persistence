from fastapi import APIRouter, Request, HTTPException
from models.bands import Band
from bson import ObjectId
from typing import List, Optional
import re

router = APIRouter(prefix="", tags=["bands"])

def serialize_band(doc: dict) -> dict:
    doc["_id"] = str(doc["_id"])
    return doc

def ensure_object_id(id_str: str) -> ObjectId:
    if not ObjectId.is_valid(id_str):
        raise HTTPException(status_code=400, detail="Invalid ID format")
    return ObjectId(id_str)


@router.get("/")
async def get_all_bands(request: Request):
    collection = request.app.db.bands
    bands = list(collection.find())
    bands = [serialize_band(b) for b in bands]
    return {"bands": bands}


@router.post("/")
async def create_band(band: Band, request: Request):
    collection = request.app.db.bands
    result = collection.insert_one(band.model_dump())
    return {"inserted_id": str(result.inserted_id)}


@router.get("/{band_id}")
async def get_band_by_id(band_id: str, request: Request):
    collection = request.app.db.bands
    _id = ensure_object_id(band_id)
    doc = collection.find_one({"_id": _id})
    if not doc:
        raise HTTPException(status_code=404, detail="Band not found")
    return serialize_band(doc)


@router.put("/{band_id}")
async def update_band(band_id: str, band: Band, request: Request):
    collection = request.app.db.bands
    _id = ensure_object_id(band_id)
    result = collection.update_one({"_id": _id}, {"$set": band.model_dump()})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Band not found or no changes applied")
    return {"updated_count": result.modified_count}


@router.delete("/{band_id}")
async def delete_band(band_id: str, request: Request):
    collection = request.app.db.bands
    _id = ensure_object_id(band_id)
    result = collection.delete_one({"_id": _id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Band not found")
    return {"message": f"Band successfully deleted {band_id}"}


@router.get("/name/{name}")
async def get_bands_by_name(name: str, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"name": {"$regex": f"^{re.escape(name)}$", "$options": "i"}})
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/genre/{genre}")
async def get_bands_by_genre(genre: str, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"genre": {"$regex": f"^{re.escape(genre)}$", "$options": "i"}})
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/origin_city/{city}")
async def get_bands_by_origin_city(city: str, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"origin_city": {"$regex": f"^{re.escape(city)}$", "$options": "i"}})
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/country/{country}")
async def get_bands_by_country(country: str, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"country": {"$regex": f"^{re.escape(country)}$", "$options": "i"}})
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/metal_god/{flag}")
async def get_bands_by_metal_god(flag: bool, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"metal_god": flag})
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/member/{member}")
async def get_bands_by_member(member: str, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({
        "membros_atuais": {
            "$elemMatch": {"$regex": f"^{re.escape(member)}$", "$options": "i"}
        }
    })
    return {"bands": [serialize_band(d) for d in cursor]}


@router.get("/anoFormacao/{year}")
async def get_bands_by_year(year: int, request: Request):
    collection = request.app.db.bands
    cursor = collection.find({"anoFormacao": year})
    return {"bands": [serialize_band(d) for d in cursor]}
