import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tuygu_xona.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Memory(Base):
    __tablename__ = "memories"
    id = Column(Integer, primary_key=True, index=True)
    room = Column(String(120), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    color = Column(String(20), nullable=False)
    img = Column(Text, default="")


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Tuygu Xonasi API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://sharofatxonmadaminova99-crypto.github.io"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MemoryIn(BaseModel):
    title: str
    color: str
    img: str = ""


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/rooms/{room}/memories")
def list_memories(room: str):
    db = SessionLocal()
    try:
        rows = (
            db.query(Memory)
            .filter(Memory.room == room)
            .order_by(Memory.id.desc())
            .all()
        )
        return [
            {"id": r.id, "title": r.title, "color": r.color, "img": r.img}
            for r in rows
        ]
    finally:
        db.close()


@app.post("/rooms/{room}/memories", status_code=201)
def create_memory(room: str, payload: MemoryIn):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title required")
    db = SessionLocal()
    try:
        item = Memory(
            room=room,
            title=title,
            color=payload.color,
            img=payload.img.strip(),
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return {
            "id": item.id,
            "title": item.title,
            "color": item.color,
            "img": item.img,
        }
    finally:
        db.close()
