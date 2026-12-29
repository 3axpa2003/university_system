import unittest
from datetime import time

from src.university.domain.entities import Course, Professor, Student
from src.university.application.services import CourseService
from src.university.domain.exceptions import (
    InvalidCourseError,
    DuplicateCourseCodeError,
    ProfessorNotFoundError,
    ProfessorScheduleConflictError,
)


class FakeCourseRepository:

    def __init__(self):
        self.courses = []

    def add(self, course):
        self.courses.append(course)

    def get_all(self):
        return self.courses


class FakeUserRepository:

    def __init__(self):
        self.users = []

    def get_by_id(self, user_id):
        for user in self.users:
            if user.id == user_id:
                return user
        return None


class TestCourseService(unittest.TestCase):

    def setUp(self):
        self.course_repository = FakeCourseRepository()
        self.user_repository = FakeUserRepository()

        self.professor = Professor(
            id=1,
            first_name="Ali",
            last_name="Ahmadi",
            email="ali@example.com",
            national_id="1234567890",
            professor_number="P100",
            department="Computer Engineering"
        )

        self.user_repository.users.append(self.professor)

        self.service = CourseService(
            self.course_repository,
            self.user_repository
        )

    def create_course(
        self,
        course_id=1,
        code="CS101",
        professor_id=1,
        day="Saturday",
        start=time(8, 0),
        end=time(10, 0)
    ):
        return Course(
            id=course_id,
            name="Python Programming",
            code=code,
            field="Computer Engineering",
            credits=3,
            capacity=30,
            professor_id=professor_id,
            prerequisites=[],
            day_of_week=day,
            start_time=start,
            end_time=end
        )


    def test_register_course_success(self):
        course = self.create_course()

        self.service.register_course(course)

        self.assertEqual(len(self.course_repository.courses), 1)
        self.assertIs(self.course_repository.courses[0], course)

    def test_register_course_duplicate_code(self):
        first_course = self.create_course()
        self.course_repository.add(first_course)

        second_course = self.create_course(
            course_id=2,
            code="cs101",
            start=time(10, 0),
            end=time(12, 0)
        )

        with self.assertRaises(DuplicateCourseCodeError):
            self.service.register_course(second_course)

        self.assertEqual(len(self.course_repository.courses), 1)


    def test_register_course_professor_not_found(self):
        course = self.create_course(professor_id=99)

        with self.assertRaises(ProfessorNotFoundError):
            self.service.register_course(course)

        self.assertEqual(len(self.course_repository.courses), 0)


    def test_register_course_schedule_conflict(self):
        existing_course = self.create_course()
        self.course_repository.add(existing_course)

        new_course = self.create_course(
            course_id=2,
            code="CS102",
            start=time(9, 0),
            end=time(11, 0)
        )

        with self.assertRaises(ProfessorScheduleConflictError):
            self.service.register_course(new_course)

        self.assertEqual(len(self.course_repository.courses), 1)



    def test_register_course_back_to_back(self):
        existing_course = self.create_course()
        self.course_repository.add(existing_course)

        new_course = self.create_course(
            course_id=2,
            code="CS102",
            start=time(10, 0),
            end=time(12, 0)
        )

        self.service.register_course(new_course)

        self.assertEqual(len(self.course_repository.courses), 2)


    def test_register_course_different_days(self):
        existing_course = self.create_course()
        self.course_repository.add(existing_course)

        new_course = self.create_course(
            course_id=2,
            code="CS102",
            day="Monday",
            start=time(8, 0),
            end=time(10, 0)
        )

        self.service.register_course(new_course)

        self.assertEqual(len(self.course_repository.courses), 2)


    def test_register_course_invalid_data(self):
        invalid_courses = [
            self.create_course(course_id=1),
            self.create_course(course_id=2),
            self.create_course(course_id=3),
            self.create_course(course_id=4),
        ]

        invalid_courses[0].name = ""
        invalid_courses[1].credits = 0
        invalid_courses[2].capacity = 0
        invalid_courses[3].end_time = time(7, 0)

        for course in invalid_courses:
            with self.subTest(course=course.id):
                with self.assertRaises(InvalidCourseError):
                    self.service.register_course(course)

        self.assertEqual(len(self.course_repository.courses), 0)