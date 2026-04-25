"""
API de notas — FastAPI + PostgreSQL
"""

import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.sql import func

DATABASE_URL = os.environ["DATABASE_URL"]

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


Base.metadata.create_all(bind=engine, checkfirst=True)

app = FastAPI(title="Notes API")


class NoteIn(BaseModel):
    title: str
    content: str


class NoteOut(BaseModel):
    id: int
    title: str
    content: str

    class Config:
        from_attributes = True


@app.get("/health")
def health():
    try:
        with SessionLocal() as session:
            session.execute(__import__("sqlalchemy").text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"DB unavailable: {e}")


@app.get("/notes", response_model=list[NoteOut])
def list_notes():
    with SessionLocal() as session:
        return session.query(Note).order_by(Note.id.desc()).all()


@app.post("/notes", response_model=NoteOut, status_code=201)
def create_note(note: NoteIn):
    with SessionLocal() as session:
        db_note = Note(title=note.title, content=note.content)
        session.add(db_note)
        session.commit()
        session.refresh(db_note)
        return db_note


@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int):
    with SessionLocal() as session:
        note = session.query(Note).filter(Note.id == note_id).first()
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        return note


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    with SessionLocal() as session:
        note = session.query(Note).filter(Note.id == note_id).first()
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        session.delete(note)
        session.commit()
