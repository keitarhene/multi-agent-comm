import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from sqlmodel import Session, create_engine, select
from app.models import Agent, Message

DB = "sqlite:///./agents.db"
engine = create_engine(DB, echo=False)

st.title("Multi-Agent Comm Dashboard")
with Session(engine) as s:
    agents = s.exec(select(Agent)).all()
    st.subheader("Agents")
    for a in agents:
        st.write(f"{a.name} — role: {a.role} — connected: {a.connected}")

    st.subheader("Recent messages")
    msgs = s.exec(select(Message).order_by(Message.timestamp.desc()).limit(50)).all()
    for m in msgs:
        st.write(f"[{m.timestamp}] {m.channel} {m.sender} -> {m.recipient_role or 'broadcast'}: {m.text} (routed:{m.routed_to})")
