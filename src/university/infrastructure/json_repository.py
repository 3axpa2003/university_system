import json
from pathlib import Path
from src.university.domain.entities import *
from src.university.application.interfaces import *

class JsonUserRepository(UserRepository):

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def _read_data(self) -> list[dict]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_data(self, data: list[dict]) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)


    def _to_dict(self, user: User) -> dict:
        data = {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "national_id": user.national_id
        }

        if isinstance(user, Student):
            data["type"] = "student"
            data["student_number"] = user.student_number
            data["major"] = user.major

        elif isinstance(user, Professor):
            data["type"] = "professor"
            data["professor_number"] = user.professor_number
            data["department"] = user.department
        else:
            data["type"] = "user"
        return data

    def _to_entity(self, data: dict) -> User:
        user_type = data["type"]

        if user_type == "student":
            return Student(
                id=data["id"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                email=data["email"],
                national_id=data["national_id"],
                student_number=data["student_number"],
                major=data["major"]
            )

        elif user_type == "professor":
            return Professor(
                id=data["id"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                email=data["email"],
                national_id=data["national_id"],
                professor_number=data["professor_number"],
                department=data["department"]
            )

        else:
            raise ValueError(f"Unknown user type: {user_type}")

    def get_all(self) -> list[User]:
        data = self._read_data()
        return [self._to_entity(item) for item in data]

    def get_by_email(self, email: str) -> User | None:
        data = self._read_data()

        for item in data:
            if item["email"].lower() == email.lower():
                return self._to_entity(item)

        return None

    def add(self, user: User) -> None:
        data = self._read_data()

        user_data = self._to_dict(user)

        data.append(user_data)

        self._write_data(data)

    def get_by_national_id(self, national_id: str) -> User | None:
        data = self._read_data()

        for item in data:
            if item["national_id"] == national_id:
                return self._to_entity(item)

        return None

    
    def get_by_student_number(self, student_number: str) -> Student | None:
        data = self._read_data()

        for item in data:
            if (
                item["type"] == "student"
                and item["student_number"] == student_number
            ):
                return self._to_entity(item)

        return None

    def get_by_professor_number(self, professor_number: str) -> Professor | None:
        data = self._read_data()

        for item in data:
            if (
                item["type"] == "professor"
                and item["professor_number"] == professor_number
            ):
                return self._to_entity(item)

        return None

    def get_by_id(self, user_id):
        data = self._read_data()

        for item in data:
            if item["id"] == user_id:
                return self._to_entity(item)

        return None




class JsonCourseRepository(CourseRepository):

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def _read_data(self) -> list[dict]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_data(self, data: list[dict]) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def _to_dict(self, course: Course) -> dict:
        return {
            "id": course.id,
            "name": course.name,
            "code": course.code,
            "field": course.field,
            "credits": course.credits,
            "capacity": course.capacity,
            "professor_id": course.professor_id,
            "prerequisites": course.prerequisites,
            "day_of_week": course.day_of_week,
            "start_time": (
                course.start_time.isoformat()
                if course.start_time else None
            ),
            "end_time": (
                course.end_time.isoformat()
                if course.end_time else None
            )
        }

    def _to_entity(self, data: dict) -> Course:
        return Course(
            id=data["id"],
            name=data["name"],
            code=data["code"],
            field=data["field"],
            credits=data["credits"],
            capacity=data["capacity"],
            professor_id=data["professor_id"],
            prerequisites=data["prerequisites"],
            day_of_week=data["day_of_week"],
            start_time=(
                time.fromisoformat(data["start_time"])
                if data["start_time"] else None
            ),
            end_time=(
                time.fromisoformat(data["end_time"])
                if data["end_time"] else None
            )
        )

    def add(self, course: Course) -> None:
        data = self._read_data()

        course_data = self._to_dict(course)
        data.append(course_data)

        self._write_data(data)

    def get_by_code(self, code: str) -> Course | None:
        data = self._read_data()

        for item in data:
            if item["code"] == code:
                return self._to_entity(item)

        return None

    def get_by_professor(self, professor_id: int) -> list[Course]:
        data = self._read_data()

        return [
            self._to_entity(item)
            for item in data
            if item["professor_id"] == professor_id
        ]

    def get_all(self) -> list[Course]:
        data = self._read_data()
        return [self._to_entity(item) for item in data]


    def get_by_id(self, course_id: int) -> Course | None:
        data = self._read_data()

        for item in data:
            if item["id"] == course_id:
                return self._to_entity(item)

        return None



class JsonEnrollmentRepository(EnrollmentRepository):

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def _read_data(self) -> list[dict]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_data(self, data: list[dict]) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def _to_dict(self, enrollment: Enrollment) -> dict:
        return {
            "id": enrollment.id,
            "student_id": enrollment.student_id,
            "course_id": enrollment.course_id,
            "enrollment_date": enrollment.enrollment_date.isoformat(),
            "status": enrollment.status.value
        }

    def _to_entity(self, data: dict) -> Enrollment:
        return Enrollment(
            id=data["id"],
            student_id=data["student_id"],
            course_id=data["course_id"],
            enrollment_date=date.fromisoformat(data["enrollment_date"]),
            status=EnrollmentStatus(data["status"])
        )

    def add(self, enrollment: Enrollment) -> None:
        data = self._read_data()
        data.append(self._to_dict(enrollment))
        self._write_data(data)

    def get_by_student(self, student_id: int) -> list[Enrollment]:
        data = self._read_data()

        return [
            self._to_entity(item)
            for item in data
            if item["student_id"] == student_id
        ]

    def get_by_course(self, course_id: int) -> list[Enrollment]:
        data = self._read_data()

        return [
            self._to_entity(item)
            for item in data
            if item["course_id"] == course_id
        ]

    def update_statuses(
        self,
        enrollment_ids: list[int],
        status: EnrollmentStatus
    ) -> None:
        data = self._read_data()

        for item in data:
            if item["id"] in enrollment_ids:
                item["status"] = status.value
                break

        self._write_data(data)




class JsonGradeRepository(GradeRepository):

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def _read_data(self) -> list:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_data(self, data: list) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    def _to_dict(self, grade: Grade) -> dict:
        return {
            "id": grade.id,
            "enrollment_id": grade.enrollment_id,
            "score": grade.score,
            "status": grade.status.value
        }

    def _to_entity(self, data: dict) -> Grade:
        return Grade(
            id=data["id"],
            enrollment_id=data["enrollment_id"],
            score=data["score"],
            status=GradeStatus(data["status"])
        )

    def add(self, grade: Grade) -> None:
        data = self._read_data()

        data.append(self._to_dict(grade))

        self._write_data(data)

    def get_by_enrollment(
        self, enrollment_id: int
    ) -> Grade | None:
        data = self._read_data()

        for item in data:
            if item["enrollment_id"] == enrollment_id:
                return self._to_entity(item)

        return None

    def update(self, grade: Grade) -> None:
        data = self._read_data()

        for index, item in enumerate(data):
            if item["id"] == grade.id:
                data[index] = self._to_dict(grade)
                self._write_data(data)
                return


    def get_all(self) -> list[Grade]:
        data = self._read_data()

        return [
            self._to_entity(item)
            for item in data
        ]