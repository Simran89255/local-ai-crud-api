from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Record, AIHistory
from .schemas import RecordCreate, RecordUpdate

def create_record(db: Session, data: RecordCreate) -> Record:
    record = Record(title=data.title, content=data.content)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def list_records(db: Session, skip: int = 0, limit: int = 100):
    return list(db.scalars(select(Record).order_by(Record.id.desc()).offset(skip).limit(limit)))

def get_record(db: Session, record_id: int):
    return db.get(Record, record_id)

def update_record(db: Session, record: Record, data: RecordUpdate):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)
    record.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(record)
    return record

def delete_record(db: Session, record: Record):
    db.delete(record)
    db.commit()

def save_ai_history(db: Session, question: str, answer: str, model: str):
    item = AIHistory(question=question, answer=answer, model=model)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def list_ai_history(db: Session, skip: int = 0, limit: int = 100):
    return list(db.scalars(select(AIHistory).order_by(AIHistory.id.desc()).offset(skip).limit(limit)))
