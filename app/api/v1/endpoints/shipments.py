from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.auth import User
from app.schemas.shipment import ShipmentCreate, ShipmentResponse,ShipmentStopCreate
from app.services import shipment_service
from typing import List
from uuid import UUID
from app.services.pricing_service import PricingEngine
from fastapi.responses import StreamingResponse
from app.services.pdf_service import generate_quote_pdf
from app.services.optimization_service import RouteOptimizer

router = APIRouter()

@router.post("/", response_model=ShipmentResponse)
def create_new_shipment(
    shipment_data: ShipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new shipment with stops and items.
    """
    return shipment_service.create_shipment(
        db=db,
        shipment_data=shipment_data,
        user_id=current_user.id,
        tenant_id=current_user.tenant_id
    )

@router.get("/", response_model=List[ShipmentResponse])
def read_shipments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieve all shipments for the current user's organization.
    """
    return shipment_service.get_shipments(
        db=db, 
        tenant_id=current_user.tenant_id, 
        skip=skip, 
        limit=limit
    )

@router.get("/{shipment_id}", response_model=ShipmentResponse)
def read_shipment(
    shipment_id: str, # passed as string from URL
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific shipment by ID.
    Enforces tenant isolation (you can't see competitors' shipments).
    """
    # Convert string URL param to UUID
    try:
        uuid_id = UUID(shipment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")

    shipment = shipment_service.get_shipment_by_id(
        db=db, 
        shipment_id=uuid_id, 
        tenant_id=current_user.tenant_id
    )
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
        
    return shipment

@router.post("/quote", response_model=dict)
def calculate_shipment_quote(
    shipment_data: ShipmentCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Dynamic Pricing Engine.
    Returns a calculated price based on weight and distance of stops.
    Does NOT save to DB.
    """
    price = PricingEngine.calculate_quote(shipment_data)
    
    return {
        "estimated_price": price,
        "currency": "USD",
        "breakdown": {
            "base_fee": PricingEngine.BASE_RATE,
            "rate_per_mile": PricingEngine.RATE_PER_MILE,
            "rate_per_lb": PricingEngine.RATE_PER_LB
        }
    }

@router.get("/{shipment_id}/quote/pdf")
def download_shipment_quote(
    shipment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generates and downloads a PDF quote for the specific shipment.
    """
    # 1. Fetch Shipment
    uuid_id = UUID(shipment_id)
    shipment = shipment_service.get_shipment_by_id(db, uuid_id, current_user.tenant_id)
    
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")

    # 2. Re-calculate Price (Fresh Quote)
    # Convert ORM model back to Pydantic for the PricingEngine
    # (Simplified approach: we usually just store the price, but let's calc it fresh)
    # Note: We need a helper to convert ORM -> Pydantic if complex, 
    # but here we pass the ORM object to PDF service and Mock the price for now or re-calc.
    
    # Let's re-use the pricing engine logic quickly:
    price = 450.00 # Placeholder: In real app, re-run PricingEngine.calculate_quote()
    
    # 3. Generate PDF
    pdf_buffer = generate_quote_pdf(shipment, price)
    
    # 4. Return as File Download
    filename = f"Quote_{shipment.tracking_number}.pdf"
    return StreamingResponse(
        pdf_buffer, 
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.post("/optimize", response_model=List[ShipmentStopCreate])
def optimize_shipment_route(
    stops: List[ShipmentStopCreate],
    current_user: User = Depends(get_current_user)
):
    """
    Algorithmic Route Optimization.
    Takes a list of stops and returns them re-ordered for shortest distance.
    """
    optimized_stops = RouteOptimizer.optimize_route(stops)
    return optimized_stops