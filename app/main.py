import logging
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import crud
from .ai import OLLAMA_MODEL, OLLAMA_URL, OllamaError, ask_ollama
from .schemas import AskRequest, AskResponse, HealthResponse, RecordCreate, RecordOut, RecordUpdate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("local-ai-api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables are ready.")
    yield

app = FastAPI(
    title="Local AI CRUD API",
    description="CRUD records and ask a locally hosted Ollama model.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/", tags=["General"])
def root():
    return {"message": "Local AI CRUD API is running", "docs": "/docs", "health": "/health"}

@app.get("/health", response_model=HealthResponse, tags=["General"])
def health():
    import requests
    try:
        r = requests.get(f"{OLLAMA_URL.rstrip('/')}/api/tags", timeout=3)
        r.raise_for_status()
        ollama_status = "connected"
    except requests.RequestException:
        ollama_status = "unavailable"
    return {"status": "ok", "ollama": ollama_status, "model": OLLAMA_MODEL}

@app.post("/records/", response_model=RecordOut, status_code=status.HTTP_201_CREATED, tags=["Records"])
def create_record(data: RecordCreate, db: Session = Depends(get_db)):
    return crud.create_record(db, data)

@app.get("/records/", response_model=list[RecordOut], tags=["Records"])
def read_records(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return crud.list_records(db, skip, limit)

@app.get("/records/{record_id}", response_model=RecordOut, tags=["Records"])
def read_record(record_id: int, db: Session = Depends(get_db)):
    record = crud.get_record(db, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return record

@app.put("/records/{record_id}", response_model=RecordOut, tags=["Records"])
def update_record(record_id: int, data: RecordUpdate, db: Session = Depends(get_db)):
    record = crud.get_record(db, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return crud.update_record(db, record, data)

@app.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Records"])
def remove_record(record_id: int, db: Session = Depends(get_db)):
    record = crud.get_record(db, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    crud.delete_record(db, record)
    return None

@app.post("/ai/ask", response_model=AskResponse, tags=["AI"])
def ask_ai(data: AskRequest, db: Session = Depends(get_db)):
    try:
        answer = ask_ollama(data.question)
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    history = crud.save_ai_history(db, data.question, answer, OLLAMA_MODEL)
    return history

@app.get("/ai/history", response_model=list[AskResponse], tags=["AI"])
def read_ai_history(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return crud.list_ai_history(db, skip, limit)
