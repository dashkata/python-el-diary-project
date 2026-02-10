from dotenv import load_dotenv

load_dotenv()
from fastapi import FastAPI
from app.database import engine, Base
from app.models import *
from app.routers import (
    auth,
    users,
    grade,
    subjects,
    school_classes,
    teachers,
    students,
    absence,
    homework,
    message,
    material,
    statistics,
    schedule,
    parent,
    director,
    audit,
)

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(subjects.router)
app.include_router(school_classes.router)
app.include_router(teachers.router)
app.include_router(students.router)
app.include_router(parent.router)
app.include_router(director.router)
app.include_router(grade.router)
app.include_router(absence.router)
app.include_router(homework.router)
app.include_router(message.router)
app.include_router(material.router)
app.include_router(statistics.router)
app.include_router(schedule.router)
app.include_router(audit.router)
