from sqlalchemy.orm import Session
from app.models.shipment import Shipment, ShipmentStop, ShipmentItem
from app.schemas.shipment import ShipmentCreate
from uuid import UUID

def create_shipment(db: Session, shipment_data: ShipmentCreate, user_id: UUID, tenant_id: UUID):
    # 1. Create the Parent (Shipment)
    new_shipment = Shipment(
        tracking_number=shipment_data.tracking_number,
        total_weight=shipment_data.total_weight,
        total_volume=shipment_data.total_volume,
        tenant_id=tenant_id,  # Link to the User's Company
        created_by=user_id    # Link to the User
    )
    
    db.add(new_shipment)
    db.flush() # Flush generates the ID for new_shipment without committing yet

    # 2. Create Children (Stops)
    for stop_data in shipment_data.stops:
        new_stop = ShipmentStop(
            **stop_data.model_dump(), # Unpack the Pydantic model
            shipment_id=new_shipment.id
        )
        db.add(new_stop)

    # 3. Create Children (Items)
    for item_data in shipment_data.items:
        new_item = ShipmentItem(
            **item_data.model_dump(),
            shipment_id=new_shipment.id
        )
        db.add(new_item)

    # 4. Commit everything as one transaction
    db.commit()
    db.refresh(new_shipment)
    return new_shipment


def get_shipments(db: Session, tenant_id: UUID, skip: int = 0, limit: int = 100):
    """
    Fetch all shipments belonging to the specific tenant.
    """
    return db.query(Shipment)\
             .filter(Shipment.tenant_id == tenant_id)\
             .offset(skip)\
             .limit(limit)\
             .all()

def get_shipment_by_id(db: Session, shipment_id: UUID, tenant_id: UUID):
    """
    Fetch a single shipment, BUT only if it belongs to the tenant.
    """
    return db.query(Shipment)\
             .filter(Shipment.id == shipment_id, Shipment.tenant_id == tenant_id)\
             .first()