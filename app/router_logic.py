from typing import List
from sqlmodel import Session, select
from .models import Agent

def find_targets_by_role(session: Session, role: str) -> List[Agent]:
    q = select(Agent).where(Agent.role == role)
    return session.exec(q).all()

def find_agents_in_channel(session: Session, channel: str) -> List[Agent]:
    q = select(Agent).where(Agent.connected == True)
    return session.exec(q).all()
