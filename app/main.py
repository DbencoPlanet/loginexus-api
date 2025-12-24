from fastapi import FastAPI
from app.core.database import engine, Base
# Import models so SQLAlchemy 'knows' about them before creating
from app.models import auth 
from app.api.v1.endpoints import auth as auth_router
from app.models import shipment
from app.api.v1.endpoints import auth as auth_router
from app.api.v1.endpoints import shipments as shipments_router

# Create tables automatically (Dev only)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LogiNexus API",
    description="Enterprise Logistics Management System (TMS/WMS/FMS)",
    version="1.0.0"
)

# Register the router
app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["Authentication"])

app.include_router(shipments_router.router, prefix="/api/v1/shipments", tags=["Shipments"])

@app.get("/")
async def health_check():
    return {
        "status": "healthy",
        "system": "LogiNexus Enterprise",
        "version": "v1"
    }





# from fastapi import FastAPI

# app = FastAPI(
#     title="LogiNexus API",
#     description="Enterprise Logistics Management System (TMS/WMS/FMS)",
#     version="1.0.0"
# )

# @app.get("/")
# async def health_check():
#     """
#     ELB/Health check endpoint.
#     Used by container orchestrators to know if the backend is alive.
#     """
#     return {
#         "status": "healthy",
#         "system": "LogiNexus Enterprise",
#         "version": "v1"
#     }