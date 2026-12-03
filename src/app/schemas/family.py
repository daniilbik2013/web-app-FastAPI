from pydantic import BaseModel

class RegisterFamily(BaseModel):
    name: str

class ItemGet(BaseModel):
    budget: int