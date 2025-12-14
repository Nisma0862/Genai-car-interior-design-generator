
from typing import List, Optional
from pydantic import BaseModel, Field

class GenerateRequest(BaseModel):
    brand: Optional[str] = Field(None, description="Car brand")
    model: Optional[str] = Field(None, description="Car model")
    style: Optional[str] = Field(None, description="Design style e.g., luxury, sporty, minimalist, futuristic")
    colors: List[str] = Field(default_factory=list, description="List of hex color codes or names")
    materials: List[str] = Field(default_factory=list, description="Material preferences e.g., leather, Alcantara, wood")
    lighting: Optional[str] = Field(None, description="Ambient lighting style or color")
    layout: Optional[str] = Field(None, description="Seat/dashboard layout preferences")
    prompt: Optional[str] = Field(None, description="Free-text creative prompt")

class GenerateResponse(BaseModel):
    id: str
    prompt: str
    image_url: str
    created_at: str

class DesignRecord(BaseModel):
    id: str
    prompt: str
    brand: Optional[str]
    model: Optional[str]
    style: Optional[str]
    colors: List[str]
    materials: List[str]
    lighting: Optional[str]
    layout: Optional[str]
    image_url: str
    created_at: str
