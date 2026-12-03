from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class User(BaseModel):
    id: int
    name: str
    username: str
    balance: int
    family_id: Optional[int] = None
    role: str
    created_at: datetime