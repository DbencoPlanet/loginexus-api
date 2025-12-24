from uuid import UUID
from pydantic import BaseModel, EmailStr

class TenantCreate(BaseModel):
    company_name: str
    company_slug: str  # e.g., "speedy-logistics"
    email: EmailStr
    password: str
    full_name: str

class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    tenant_id: UUID
    role: str

    
class Token(BaseModel):
    access_token: str
    token_type: str

    class Config:
        from_attributes = True # Allows Pydantic to read SQLAlchemy models