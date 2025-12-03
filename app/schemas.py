from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Optional[str] = "staff"

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    email: EmailStr
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ReportCreate(BaseModel):
    category: str
    message: str

class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    category: str
    message: str
    created_at: datetime
    user_id: int
