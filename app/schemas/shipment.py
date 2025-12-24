from typing import List, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from app.models.shipment import ShipmentStatus, StopType

# 1. Item Schema
class ShipmentItemCreate(BaseModel):
    description: str
    quantity: int
    weight: float
    width: Optional[float] = None
    height: Optional[float] = None
    length: Optional[float] = None

class ShipmentItemResponse(ShipmentItemCreate):
    id: UUID
    class Config:
        from_attributes = True

# 2. Stop Schema
class ShipmentStopCreate(BaseModel):
    sequence_number: int
    stop_type: StopType
    address_line: str
    city: str
    state: str
    zip_code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    scheduled_arrival: Optional[datetime] = None

class ShipmentStopResponse(ShipmentStopCreate):
    id: UUID
    class Config:
        from_attributes = True

# 3. Parent Shipment Schema
class ShipmentCreate(BaseModel):
    tracking_number: str
    total_weight: float
    total_volume: float
    
    # Nested Lists (The Magic Part)
    stops: List[ShipmentStopCreate]
    items: List[ShipmentItemCreate]
    

class ShipmentStopCreate(BaseModel):
    sequence_number: int
    stop_type: StopType
    address_line: str
    city: str
    state: str
    zip_code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    scheduled_arrival: Optional[datetime] = None

class ShipmentResponse(BaseModel):
    id: UUID
    tracking_number: str
    status: ShipmentStatus
    total_weight: float
    price_quoted: Optional[float]
    tenant_id: UUID
    created_at: datetime
    
    # Return full nested structure
    stops: List[ShipmentStopResponse]
    items: List[ShipmentItemResponse]

    class Config:
        from_attributes = True