from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import audit, dashboard, documents, kyc, merchants, reconciliation


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Zola Pay Automation Console",
    description="AI-driven RPA framework for back-office document processing (invoice "
    "reconciliation & KYC verification) — MVP built from the thesis 'Digitizing Back "
    "Office Operations Through AI-Driven Robotic Process Automation'.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(documents.router)
app.include_router(reconciliation.router)
app.include_router(kyc.router)
app.include_router(dashboard.router)
app.include_router(audit.router)
app.include_router(merchants.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
