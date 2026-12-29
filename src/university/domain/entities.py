
from dataclasses import dataclass, field
from datetime import date, time
from enum import Enum


class EnrollmentStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    CANCELLED = "cancelled"


class GradeStatus(Enum):
    PENDING = "pending"
    FINALIZED = "finalized"


@dataclass
class User:
    id: int
    first_name: str
    last_name: str
    email: str
    national_id: str


@dataclass
class Student(User):
    student_number: str
    major: str


@dataclass
class Professor(User):
    professor_number: str
    department: str


@dataclass
class Course:
    id: int
    name: str
    code: str
    field: str
    credits: int
    capacity: int
    professor_id: int
    prerequisites: list[int] = field(default_factory=list)
    day_of_week: str = ""
    start_time: time | None = None
    end_time: time | None = None


@dataclass
class Enrollment:
    id: int
    student_id: int
    course_id: int
    enrollment_date: date
    status: EnrollmentStatus


@dataclass
class Grade:
    id: int
    enrollment_id: int
    score: float | None = None
    status: GradeStatus = GradeStatus.PENDING
