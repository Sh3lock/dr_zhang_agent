from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Literal
from datetime import date

class Price(BaseModel):
    value: float = Field(..., description="Current market price")
    currency: str = Field("CNY", description="Currency (e.g. CNY, USD)")
    range_min: Optional[float] = Field(None, description="Minimum price in range")
    range_max: Optional[float] = Field(None, description="Maximum price in range")
    date: str = Field(..., description="Date of the price quote (YYYY-MM-DD)")
    source: str = Field(..., description="URL or Name of the source")
    url: Optional[str] = Field(None, description="Direct link to the price source")

class Properties(BaseModel):
    density: float = Field(..., description="Density in g/cm3")
    melt_index: float = Field(..., description="Melt Flow Index in g/10min")
    tensile_strength: Optional[float] = Field(None, description="Tensile Strength in MPa")
    function_description: Optional[str] = Field(None, description="Key functional properties (e.g. High Shrinkage)")

class Material(BaseModel):
    grade_name: str = Field(..., description="Commercial Grade Name (e.g. 7042)")
    category: Literal["LLDPE", "LDPE", "HDPE", "mLLDPE", "Other"] = Field(..., description="Polymer category")
    price: Price
    properties: Properties
    tags: List[str] = Field(default_factory=list, description="Tags like 'General', 'High Shrink', 'Expensive'")
    notes: Optional[str] = Field(None, description="Additional context from TDS")

class MaterialDatabase(BaseModel):
    materials: List[Material]
    updated_at: str
    version: str = "1.0"
