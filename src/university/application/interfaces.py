from abc import ABC, abstractmethod
from src.university.domain.entities import *

class UserRepository(ABC):

    @abstractmethod
    def add(self, user: User) -> None:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        pass

    @abstractmethod
    def get_all(self) -> list[User]:
        pass
    
    @abstractmethod
    def get_by_national_id(self, national_id: str) -> User | None:
        pass

    @abstractmethod
    def get_by_student_number(self, student_number: str) -> Student | None:
        pass

    @abstractmethod
    def get_by_professor_number(self, professor_number: str) -> Professor | None:
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None:
        pass


class CourseRepository(ABC):

    @abstractmethod
    def add(self, course: Course) -> None:
        pass

    @abstractmethod
    def get_by_code(self, code: str) -> Course | None:
        pass

    @abstractmethod
    def get_by_professor(self, professor_id: int) -> list[Course]:
        pass

    @abstractmethod
    def get_all(self) -> list[Course]:
        pass

    @abstractmethod
    def get_by_id(self, course_id: int) -> Course | None:
        pass


class EnrollmentRepository(ABC):

    @abstractmethod
    def add(self, enrollment: Enrollment) -> None:
        pass

    @abstractmethod
    def get_by_student(self, student_id: int) -> list[Enrollment]:
        pass

    @abstractmethod
    def get_by_course(self, course_id: int) -> list[Enrollment]:
        pass

    @abstractmethod
    def update_statuses(
        self,
        enrollment_id: list[int],
        status: EnrollmentStatus
    ) -> None:
        pass


class GradeRepository(ABC):

    @abstractmethod
    def add(self, grade: Grade) -> None:
        pass

    @abstractmethod
    def get_by_enrollment(
        self, enrollment_id: int
    ) -> Grade | None:
        pass

    @abstractmethod
    def update(self, grade: Grade) -> None:
        pass

    @abstractmethod
    def get_all(self) -> list[Grade]:
        pass