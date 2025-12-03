from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: str = Field(default="staff")  # 'admin' или 'staff'
    reports: list["Report"] = Relationship(back_populates="author")

class Report(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    category: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: int = Field(foreign_key="user.id")
    author: Optional[User] = Relationship(back_populates="reports")

