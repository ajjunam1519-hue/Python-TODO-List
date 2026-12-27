from sqlalchemy import Column, DateTime, Integer, String, TIMESTAMP
from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP
from sqlalchemy.orm import declarative_base
from datetime import datetime
from sqlalchemy import Column, String

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    role = Column(String)
    password = Column(String)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    last_login = Column(TIMESTAMP, nullable=True)

class Task(Base):
    __tablename__ = "task"

    task_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    category_id = Column(Integer, ForeignKey("category.category_id")) 
    title = Column(String)
    description = Column(String)
    status = Column(String,default="pending")
    priority = Column(String)
    due_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

class Category(Base):
    __tablename__ = "category"

    category_id = Column(Integer, primary_key=True, index=True)
    category_name = Column(String)

class VoiceCommand(Base):
    __tablename__ = "voice_command"

    command_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    command_text = Column(String)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)