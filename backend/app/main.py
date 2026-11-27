from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, engine, SessionLocal
from app.api.routes import router
from app.core.config import settings
from app.seed import seed

app = FastAPI(title="AI Cashless Claims Copilot", version="1.0.0",
              description="Hackathon demo API for explainable cashless claim workflow.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list or ["*"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

@app.on_event("startup")
def startup():
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    try: seed(db)
    finally: db.close()

@app.get("/health")
def health(): return {"status":"ok","service":"cashless-claims-copilot"}
