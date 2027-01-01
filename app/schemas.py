from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class RecordCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""

class RecordUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = None

class RecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=10000)

class AskResponse(BaseModel):
    id: int
    question: str
    answer: str
    model: str
    created_at: datetime

class HealthResponse(BaseModel):
    status: str
    ollama: str
    model: str
