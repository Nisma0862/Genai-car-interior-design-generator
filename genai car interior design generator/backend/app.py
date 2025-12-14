
import os
import uuid
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from schemas import GenerateRequest, GenerateResponse, DesignRecord
from models.generator import GenAIEngine

ENGINE_NAME = os.environ.get("ENGINE", "placeholder")
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "outputs"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="GenAI Car Interior Design Generator", version="1.0.0")

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve outputs
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")

engine = GenAIEngine(engine_name=ENGINE_NAME, output_dir=str(OUTPUT_DIR))

# In-memory gallery index for demo; swap with DB in production
GALLERY: List[DesignRecord] = []

@app.get("/health")
def health():
    return {"status": "ok", "engine": ENGINE_NAME}

@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    try:
        design_id = uuid.uuid4().hex
        result = engine.generate_design(design_id=design_id, req=req)
        # Index record
        record = DesignRecord(
            id=design_id,
            prompt=result.prompt,
            brand=req.brand,
            model=req.model,
            style=req.style,
            colors=req.colors,
            materials=req.materials,
            lighting=req.lighting,
            layout=req.layout,
            image_url=result.image_url,
            created_at=result.created_at,
        )
        GALLERY.append(record)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/gallery", response_model=List[DesignRecord])
def gallery():
    return list(reversed(GALLERY))  # newest first

@app.get("/designs/{design_id}", response_model=DesignRecord)
def get_design(design_id: str):
    for rec in GALLERY:
        if rec.id == design_id:
            return rec
    raise HTTPException(status_code=404, detail="Design not found")
