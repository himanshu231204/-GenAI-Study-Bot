# backend/db.py

import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker
import json

Base = declarative_base()

class Flashcard(Base):
    __tablename__ = "flashcards"
    id = Column(Integer, primary_key=True)
    question = Column(Text)
    answer = Column(Text)
    embedding = Column(Text)

class PomodoroSession(Base):
    __tablename__ = "pomodoro"
    id = Column(Integer, primary_key=True)
    duration_min = Column(Integer)
    timestamp = Column(String)

DB_PATH = "sqlite:///studybot.db"
engine = create_engine(DB_PATH, future=True)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def save_flashcard(q, a, emb):
    s = SessionLocal()
    obj = Flashcard(question=q, answer=a, embedding=json.dumps(emb))
    s.add(obj)
    s.commit()
    s.close()

def get_all_flashcards():
    s = SessionLocal()
    rows = s.query(Flashcard).all()
    s.close()
    return rows

def search_similar(query_emb, top_k=5):
    import numpy as np
    s = SessionLocal()
    rows = s.query(Flashcard).all()
    s.close()

    scored = []
    qv = np.array(query_emb)

    for r in rows:
        ev = json.loads(r.embedding)
        ev = np.array(ev)
        sim = float((qv @ ev) / ((np.linalg.norm(qv) * np.linalg.norm(ev)) + 1e-9))
        scored.append((sim, r))

    scored.sort(reverse=True, key=lambda x: x[0])
    return scored[:top_k]

def save_pomodoro(minutes, timestamp):
    s = SessionLocal()
    obj = PomodoroSession(duration_min=minutes, timestamp=timestamp)
    s.add(obj)
    s.commit()
    s.close()

def get_pomodoro_stats():
    s = SessionLocal()
    rows = s.query(PomodoroSession).all()
    s.close()
    return rows
