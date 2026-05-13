from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column, JSON
from sqlmodel import Field, SQLModel


class ResumeStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class JobDescription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    required_skills: Optional[list[str]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Resume(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    filepath: str
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: ResumeStatus = Field(default=ResumeStatus.PENDING)
    job_id: Optional[int] = Field(default=None, foreign_key="jobdescription.id")
    recruiter_email: Optional[str] = None
    file_hash: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: Optional[list[str]] = Field(default=None, sa_column=Column(JSON))
    experience: Optional[str] = None
    education: Optional[str] = None
    score: Optional[float] = None
    duplicate_of: Optional[int] = None
    error: Optional[str] = None
    parsed_text: Optional[str] = None
