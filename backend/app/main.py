from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path
import json
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, DateTime, Integer, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from .classifier import classify

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine(f"sqlite:///{ROOT/'resqmesh.db'}", connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine, expire_on_commit=False)
class Base(DeclarativeBase): pass
class Incident(Base):
    __tablename__ = 'incidents'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    message: Mapped[str] = mapped_column(Text)
    sender_id: Mapped[str] = mapped_column(String)
    priority: Mapped[str] = mapped_column(String)
    confidence: Mapped[float]
    status: Mapped[str] = mapped_column(String, default='RECEIVED')
    route: Mapped[str] = mapped_column(Text, default='[]')
    hop_count: Mapped[int] = mapped_column(Integer, default=0)
    location: Mapped[str] = mapped_column(String, default='Not shared')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
Base.metadata.create_all(engine)
app = FastAPI(title='ResQMesh API', version='1.0.0', description='Academic emergency-messaging prototype API')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
clients: set[WebSocket] = set()
class Incoming(BaseModel):
    message: str = Field(min_length=3, max_length=2000)
    sender_id: str = 'DEMO-SENDER'
    route: list[str] = Field(default_factory=list)
    location: str = 'Not shared'
    created_at: datetime | None = None

async def broadcast(payload):
    dead=[]
    for ws in clients:
        try: await ws.send_text(json.dumps(payload, default=str))
        except Exception: dead.append(ws)
    for ws in dead: clients.discard(ws)

def serialize(x):
    return {'id':x.id,'message':x.message,'sender_id':x.sender_id,'priority':x.priority,'confidence':x.confidence,'status':x.status,'route':json.loads(x.route),'hop_count':x.hop_count,'location':x.location,'created_at':x.created_at.isoformat(),'received_at':x.received_at.isoformat()}
@app.get('/api/health')
def health(): return {'status':'online','service':'ResQMesh API','mode':'prototype'}
@app.post('/api/messages/receive')
async def receive(data: Incoming):
    triage=classify(data.message); now=datetime.now(timezone.utc); route=data.route or [data.sender_id,'GATEWAY']
    row=Incident(id='RQ-'+uuid4().hex[:8].upper(),message=data.message,sender_id=data.sender_id,priority=triage['priority'],confidence=triage['confidence'],status='DELIVERED_TO_SERVER',route=json.dumps(route),hop_count=max(0,len(route)-1),location=data.location,created_at=data.created_at or now,received_at=now)
    with Session() as db: db.add(row); db.commit(); db.refresh(row); result=serialize(row)
    await broadcast({'type':'incident_received','incident':result})
    return result
@app.get('/api/messages')
def messages():
    with Session() as db: rows=db.query(Incident).order_by(Incident.received_at.desc()).all(); return [serialize(x) for x in rows]
@app.get('/api/messages/{message_id}')
def get_message(message_id:str):
    with Session() as db:
        x=db.get(Incident,message_id)
        if not x: raise HTTPException(404,'Incident not found')
        return serialize(x)
@app.get('/api/analytics')
def analytics():
    with Session() as db:
        rows=db.query(Incident).all(); counts={p:sum(x.priority==p for x in rows) for p in ['CRITICAL','URGENT','ROUTINE']}
        return {'total':len(rows),'by_priority':counts,'delivered':len(rows),'average_hops':round(sum(x.hop_count for x in rows)/len(rows),2) if rows else 0}
@app.websocket('/ws/live')
async def live(ws:WebSocket):
    await ws.accept(); clients.add(ws)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect: clients.discard(ws)
