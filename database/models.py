from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Ticket:
    id: int
    user_id: int
    admin_msg_id: int
    status: str
    created_at: datetime
    closed_at: Optional[datetime] = None


@dataclass
class Message:
    id: int
    ticket_id: int
    user_id: int
    message_text: Optional[str]
    media_type: Optional[str]
    media_file_id: Optional[str]
    is_from_admin: bool
    created_at: datetime
