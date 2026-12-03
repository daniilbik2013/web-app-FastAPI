from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class Task(BaseModel):
    id: int
    family_id: int
    title: str = Field(min_length=5, max_length=100)
    description: str = Field(min_length=10, max_length=300)
    reward: int
    status: str = Field(min_length=2, max_length=25)
    assigned_to: Optional[int] = None
    assigned_name: Optional[str] = None
    created_at: datetime