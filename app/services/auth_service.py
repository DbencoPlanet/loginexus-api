from sqlalchemy.orm import Session
from app.models.auth import Tenant, User, UserRole
from app.schemas.auth import TenantCreate
from app.core.security import get_password_hash

def create_tenant_with_admin(db: Session, data: TenantCreate):
    # 1. Start Transaction implicitly via Session
    
    # 2. Check if tenant slug already exists
    existing_tenant = db.query(Tenant).filter(Tenant.slug == data.company_slug).first()
    if existing_tenant:
        raise ValueError("Company URL (slug) already exists.")

    # 3. Check if email already exists
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise ValueError("Email already registered.")

    try:
        # 4. Create Tenant
        new_tenant = Tenant(
            name=data.company_name,
            slug=data.company_slug
        )
        db.add(new_tenant)
        db.flush() # Generates ID for new_tenant but doesn't commit yet

        # 5. Create Admin User linked to Tenant
        new_user = User(
            email=data.email,
            hashed_password=get_password_hash(data.password),
            full_name=data.full_name,
            role=UserRole.ADMIN,
            tenant_id=new_tenant.id
        )
        db.add(new_user)
        
        # 6. Commit both
        db.commit()
        db.refresh(new_user)
        return new_user

    except Exception as e:
        db.rollback() # Undo everything if anything failed
        raise e