from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, users, categories, products, orders
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.database import Base, engine, SessionLocal
from app.models.user import User, RoleEnum
from app.core.security import hash_password

# Create all database tables (for quick start / demo purposes).
# For production use, prefer Alembic migrations instead of create_all().
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Advanced FastAPI + MySQL e-commerce backend: JWT auth, "
                 "role-based authorization, soft delete, pagination/search/"
                 "sort/filter, relationships, orders, and transactions.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(users.router, prefix=settings.API_V1_PREFIX)
app.include_router(categories.router, prefix=settings.API_V1_PREFIX)
app.include_router(products.router, prefix=settings.API_V1_PREFIX)
app.include_router(orders.router, prefix=settings.API_V1_PREFIX)


@app.on_event("startup")
def create_first_admin():
    """Creates a default admin account on first run, if one doesn't exist yet."""
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == settings.FIRST_ADMIN_EMAIL).first()
        if not admin:
            admin = User(
                full_name="Super Admin",
                email=settings.FIRST_ADMIN_EMAIL,
                hashed_password=hash_password(settings.FIRST_ADMIN_PASSWORD),
                role=RoleEnum.admin,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()


@app.get("/", tags=["Health"])
def health_check():
    return {
        "success": True,
        "message": "E-Commerce API is up and running",
        "docs": "/docs",
    }
