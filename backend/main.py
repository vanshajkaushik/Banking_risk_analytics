import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure root is in sys.path
sys_path = Path(__file__).resolve().parent.parent
if str(sys_path) not in sys.path:
    sys.path.insert(0, str(sys_path))

from backend.config import settings
from backend.api import (
    customers, loans, deposits, credit_cards,
    import_data, manual_entry, data_quality,
    pipeline_router, analytics
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Internal Banking Risk Analytics & Financial Intelligence System REST API"
)

# Configure CORS
origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(analytics.router, prefix="/api")
app.include_router(customers.router, prefix="/api")
app.include_router(loans.router, prefix="/api")
app.include_router(deposits.router, prefix="/api")
app.include_router(credit_cards.router, prefix="/api")
app.include_router(import_data.router, prefix="/api")
app.include_router(manual_entry.router, prefix="/api")
app.include_router(data_quality.router, prefix="/api")
app.include_router(pipeline_router.router, prefix="/api")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "database": settings.DATABASE_URL.split("///")[-1] if "sqlite" in settings.DATABASE_URL else "PostgreSQL"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=True)
