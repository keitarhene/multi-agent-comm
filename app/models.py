from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Agent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    role: str
    endpoint: Optional[str] = None
    connected: bool = False
    last_seen: Optional[datetime] = None

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    channel: str
    sender: str
    recipient_role: Optional[str] = None
    text: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    routed_to: Optional[str] = None
