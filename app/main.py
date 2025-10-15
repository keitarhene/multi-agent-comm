import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from sqlmodel import SQLModel, create_engine, Session, select
from .models import Agent, Message
from .router_logic import find_targets_by_role, find_agents_in_channel
from typing import Dict

DB_FILE = "sqlite:///./agents.db"
engine = create_engine(DB_FILE, echo=False)
app = FastAPI()

SQLModel.metadata.create_all(engine)

connections: Dict[str, WebSocket] = {}

@app.post("/register_agent")
async def register_agent(agent: Agent):
    with Session(engine) as session:
        session.add(agent)
        session.commit()
        session.refresh(agent)
    return {"status":"ok", "agent_id": agent.id}

@app.websocket("/ws/{agent_name}")
async def agent_ws(websocket: WebSocket, agent_name: str):
    await websocket.accept()
    with Session(engine) as session:
        q = select(Agent).where(Agent.name == agent_name)
        existing = session.exec(q).first()
        if existing:
            existing.connected = True
            session.add(existing); session.commit()
    connections[agent_name] = websocket
    try:
        while True:
            data = await websocket.receive_json()
            channel = data.get("channel", "default")
            text = data.get("text", "")
            recipient_role = data.get("recipient_role")
            msg = Message(channel=channel, sender=agent_name, recipient_role=recipient_role, text=text)
            with Session(engine) as session:
                session.add(msg); session.commit(); session.refresh(msg)

            # determine targets
            with Session(engine) as session:
                if recipient_role:
                    t = find_targets_by_role(session, recipient_role)
                else:
                    t = find_agents_in_channel(session, channel)
                targets = [a.name for a in t]

            for tname in targets:
                if tname == agent_name:
                    continue
                ws = connections.get(tname)
                if ws:
                    await ws.send_json({
                        "from": agent_name,
                        "channel": channel,
                        "text": text,
                        "recipient_role": recipient_role,
                    })
                    with Session(engine) as session:
                        msg.routed_to = tname
                        session.add(msg); session.commit()
                else:
                    pass

    except WebSocketDisconnect:
        connections.pop(agent_name, None)
        with Session(engine) as session:
            q = select(Agent).where(Agent.name == agent_name)
            agent = session.exec(q).first()
            if agent:
                agent.connected = False
                session.add(agent); session.commit()
