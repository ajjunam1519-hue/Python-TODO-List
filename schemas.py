from pydantic import BaseModel,EmailStr
from datetime import datetime
from typing import Optional
class UserCreate(BaseModel):
    name:str
    email:EmailStr
    role:str
    password:str
    confirm_password:str
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TaskCreate(BaseModel):
    user_id: int
    category_id: int
    title: str
    description: str
    priority: str
    due_date: datetime

class TaskUpdate(BaseModel):
    title: str
    description: str
    priority: str
    category_id: int
    due_date: Optional[datetime] = None

class TaskResponse(BaseModel):
    task_id: int
    user_id: int
    category_id: int
    title: str
    description: str
    priority: str
    status: str
    due_date: Optional[datetime]

    class Config:
        from_attributes = True

class VoiceCommandCreate(BaseModel):
    user_id: int
    command_text: str