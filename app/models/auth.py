import uuid
from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"           # Can configure the system
    DISPATCHER = "dispatcher" # Can assign loads
    DRIVER = "driver"         # Can only see assigned loads
    SHIPPER = "shipper"       # External customer view

class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False) # e.g., "FedEx Ground"
    slug = Column(String, unique=True, index=True) # e.g., "fedex-ground"
    
    # Settings (JSON support can be added later, for now simple fields)
    address = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="tenant")

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # RBAC (Role Based Access Control)
    role = Column(Enum(UserRole), default=UserRole.DISPATCHER)

    # FOREIGN KEY: The Multi-Tenancy Anchor
    # Every user MUST belong to a tenant.
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)

    # Relationships
    tenant = relationship("Tenant", back_populates="users")