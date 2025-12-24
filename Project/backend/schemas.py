from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    region: str

class User(BaseModel):
    username: str
    region: str
