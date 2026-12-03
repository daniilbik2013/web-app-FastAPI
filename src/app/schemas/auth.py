from pydantic import BaseModel

class RegisterUser(BaseModel):
    name: str
    username: str
    password: str
    role: str