from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import engine, SessionLocal
import models
import schemas
from passlib.context import CryptContext
from datetime import datetime
from typing import List
from schemas import TaskResponse
import dateparser
from pydantic import BaseModel
from models import Task
from dateparser.search import search_dates

# ✅ NEW IMPORT (for updating last login time)
from datetime import datetime

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    
    if user.password != user.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = pwd_context.hash(user.password)

    new_user = models.User(
        name=user.name,
        email=user.email,
        role=user.role,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}

@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):

    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="Email not registered")

    if not pwd_context.verify(user.password, str(db_user.password)):
        raise HTTPException(status_code=400, detail="Incorrect password")

    db_user.last_login = datetime.utcnow()# type:ignore
    db.commit()

    return {"message": "Login successful","user_id": db_user.user_id}


@app.post("/tasks")
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.user_id == task.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    category = db.query(models.Category).filter(
        models.Category.category_id == task.category_id
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    new_task = models.Task(
        user_id=task.user_id,
        category_id=task.category_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        due_date=task.due_date,
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {"message": "Task created successfully"}

@app.get("/tasks/{user_id}")
def get_tasks(user_id: int, db: Session = Depends(get_db)):

    tasks = db.query(models.Task).filter(models.Task.user_id == user_id).all()
    
    return [
    {
        "task_id": t.task_id,
        "title": t.title,
        "description": t.description,
        "priority": t.priority,
        "status": t.status,
        "category_id": t.category_id,
        "due_date": t.due_date
    }
    for t in tasks
]
@app.get("/category")

def get_categories(db: Session = Depends(get_db)):
    categories = db.query(models.Category).all()

    return [
        {
            "category_id": c.category_id,
            "category_name": c.category_name
        }
        for c in categories
    ]

@app.get("/tasks")
def get_all_tasks(db: Session = Depends(get_db)):
    tasks = db.query(models.Task).all()
    return tasks

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(models.Task.task_id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}

@app.put("/tasks/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(models.Task.task_id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "completed" # type: ignore
    db.commit()

    return {"message": "Task marked as completed"}

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db)):

    db_task = db.query(models.Task).filter(models.Task.task_id == task_id).first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.title = task.title # type: ignore
    db_task.description = task.description # type: ignore
    db_task.priority = task.priority # type: ignore
    db_task.category_id = task.category_id # type: ignore
    db_task.due_date = task.due_date # type: ignore

    db.commit()

    return {"message": "Task updated successfully"}

@app.post("/voice-command")
def save_voice_command(cmd: schemas.VoiceCommandCreate, db: Session = Depends(get_db)):

    new_command = models.VoiceCommand(
        user_id=cmd.user_id,
        command_text=cmd.command_text
    )

    db.add(new_command)
    db.commit()

    return {"message": "Voice command saved"}

class VoiceCommand(BaseModel):
    userId: int
    text: str


@app.post("/voice-task")
async def create_voice_task(command: VoiceCommand, db: Session = Depends(get_db)):

    text = command.text.lower()
    user_id = command.userId

    # Save voice command
    new_command = models.VoiceCommand(
        user_id=user_id,
        command_text=text
    )

    db.add(new_command)
    db.commit()

    # Remove trigger words
    clean_text = text.replace("add task", "").replace("add", "").strip()

    # Detect date inside sentence
    date_result = search_dates(
        clean_text,
        settings={"PREFER_DATES_FROM": "future"}
    )

    due_date = None

    if date_result:
        due_date = date_result[0][1]   # extract datetime object

    # Remove date words from title
    title = clean_text

    date_words = [
        "tomorrow","today","next","monday","tuesday","wednesday",
        "thursday","friday","saturday","sunday","pm","am",
        "at","in","after","days","day","week"
    ]

    for word in date_words:
        title = title.replace(word, "")

    title = title.strip()

    # Create task
    new_task = models.Task(
        user_id=user_id,
        category_id=1,
        title=title,
        description="",
        priority="medium",
        due_date=due_date,
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {"success": True, "task": new_task}

@app.delete("/voice-delete")
def delete_task_by_voice(data: dict, db: Session = Depends(get_db)):

    title = data["title"].lower()
    user_id = data["user_id"]

    task = db.query(models.Task).filter(
        models.Task.user_id == user_id,
        models.Task.title.ilike(f"%{title}%")
    ).first()

    if not task:
        return {"success": False}

    db.delete(task)
    db.commit()

    return {"success": True}

@app.put("/voice-complete")
def complete_task_by_voice(data: dict, db: Session = Depends(get_db)):

    title = data["title"].lower()
    user_id = data["user_id"]

    task = db.query(models.Task).filter(
        models.Task.user_id == user_id,
        models.Task.title.ilike(f"%{title}%")
    ).first()

    if not task:
        return {"success": False}

    task.status = "completed" # type: ignore

    db.commit()

    return {"success": True}

@app.put("/voice-update")
def update_task_by_voice(data: dict, db: Session = Depends(get_db)):

    identifier = data["title"].lower()
    user_id = data["user_id"]

    task = db.query(models.Task).filter(
        models.Task.user_id == user_id,
        models.Task.title.ilike(f"%{identifier}%")
    ).first()

    if not task:
        return {"success": False}

    changed = []

    new_title = data.get("new_title")
    if new_title:
        task.title = new_title # type: ignore
        changed.append("title")

    priority = data.get("priority")
    if priority in ("high", "medium", "low"):
        task.priority = priority # type: ignore
        changed.append("priority")

    description = data.get("description")
    if description is not None:
        task.description = description # type: ignore
        changed.append("description")

    due_text = data.get("due_text")
    if due_text:
        date_result = search_dates(due_text, settings={"PREFER_DATES_FROM": "future"})
        if date_result:
            task.due_date = date_result[0][1] # type: ignore
            changed.append("due_date")

    if not changed:
        return {"success": False}

    db.commit()
    db.refresh(task)

    return {"success": True, "task": task, "changed": changed}

@app.get("/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.user_id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "last_login": user.last_login
    }

@app.get("/voice-history/{user_id}")
def get_voice_history(user_id: int, db: Session = Depends(get_db)):

    commands = db.query(models.VoiceCommand)\
        .filter(models.VoiceCommand.user_id == user_id)\
        .order_by(models.VoiceCommand.command_id.desc())\
        .limit(5)\
        .all()

    return commands