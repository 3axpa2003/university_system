import unittest
from src.university.domain.entities import *
from src.university.application.services import EnrollmentService
from src.university.domain.exceptions import *


class FakeUserRepository:

    def __init__(self):
        self.users = []

    def get_by_id(self, user_id):
        for user in self.users:
            if user.id == user_id:
                return user
        return None


class FakeEnrollmentRepository:
    def __init__(self):
        self.enrollments = []

    def add(self, enrollment):
        self.enrollments.append(enrollment)

    def get_by_student(self, student_id):
        return [
            e for e in self.enrollments
            if e.student_id == student_id
        ]

    def get_by_course(self, course_id):
        return [
            e for e in self.enrollments
            if e.course_id == course_id
        ]

    def update_statuses(self, enrollment_ids, status):
        for enrollment in self.enrollments:
            if enrollment.id in enrollment_ids:
                enrollment.status = status


class FakeCourseRepository:
    def __init__(self, courses=None):
        self.courses = courses or []

    def get_by_id(self, course_id):
        for course in self.courses:
            if course.id == course_id:
                return course
        return None

    def get_all(self):
        return self.courses


class FakeGradeRepository:
    def __init__(self, grades=None):
        self.grades = grades or []

    def get_by_enrollment(self, enrollment_id):
        for grade in self.grades:
            if grade.enrollment_id == enrollment_id:
                return grade
        return None


class TestEnrollmentService:
    def setUp(self):
        self.course_repository = FakeCourseRepository()
        self.enrollment_repository = FakeEnrollmentRepository()
        self.grade_repository = FakeGradeRepository()
        self.user_repository = FakeUserRepository()

        self.student = Student(
            id=1,
            first_name="زهرا",
            last_name="محرم زاده",
            email="zahra@gmail.com",
            national_id="4271649007",
            student_number="152474",
            major="مهندسی کامپیوتر"
        )

        self.professor = Professor(
            id=2,
            first_name="علی",
            last_name="محرمخانی",
            email="ali@gmail.com",
            national_id="4271649117",
            professor_number="12576",
            department="مهندسی کامپیوتر"
        )

        self.course = Course(
            id=3,
            name="مبانی کامپیوتر",
            code="527",
            field="مهندسی کامپیوتر",
            credits=3,
            capacity=30,
            professor_id=2,
            prerequisites=[],
            day_of_week="دوشنبه",
            start_time=time(8, 0),
            end_time=time(10, 0)
        )

        self.user_repository.add(self.student)
        self.user_repository.add(self.professor)
        self.course_repository.add(self.course)

        self.enrollment_service = EnrollmentService(
            enrollment_repository=self.enrollment_repository,
            course_repository=self.course_repository,
            user_repository=self.user_repository,
            grade_repository=self.grade_repository,
            min_credits=12,
            max_credits=20
        )


    def test_register_student_in_course_success(self):
        self.enrollment_service.register_student_in_course(
            student_id=1,
            course_id=3,
            enrollment_id=1
        )

        enrollments = self.enrollment_repository.get_by_student(1)

        self.assertEqual(len(enrollments), 1)

        enrollment = enrollments[0]

        self.assertEqual(enrollment.student_id, 1)
        self.assertEqual(enrollment.course_id, 3)
        self.assertEqual(enrollment.status, EnrollmentStatus.DRAFT)
        self.assertEqual(enrollment.enrollment_date, date.today())


    def test_register_course_student_not_found(self):
        with self.assertRaises(StudentNotFoundError):
            self.enrollment_service.register_student_in_course(
                student_id=99,
                course_id=3,
                enrollment_id=2
            )

        self.assertEqual(
            len(self.enrollment_repository.enrollments),
            0
        )


    def test_register_student_course_not_found(self):
        with self.assertRaises(CourseNotFoundError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=99,
                enrollment_id=2
            )

        self.assertEqual(
            len(self.enrollment_repository.enrollments),
            0
        )


    def test_register_student_duplicate_enrollment(self):
        existing_enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(existing_enrollment)

        with self.assertRaises(DuplicateEnrollmentError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=2
            )

        self.assertEqual(
            len(self.enrollment_repository.enrollments),
            1
        )

    def test_register_student_course_capacity_exceeded(self):
        self.course.capacity = 1

        existing_enrollment = Enrollment(
            id=2,
            student_id=10,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(existing_enrollment)

        with self.assertRaises(CourseCapacityExceededError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=3
            )

        self.assertEqual(
            len(self.enrollment_repository.enrollments),
            1
        )


    def test_register_student_prerequisite_not_met(self):
        self.course.prerequisites = [5]

        with self.assertRaises(PrerequisiteNotMetError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=4
            )

        self.assertEqual(
            len(self.enrollment_repository.enrollments),
            0
        )


    def test_register_student_schedule_conflict(self):
        another_course = Course(
            id=4,
            name="برنامه نویسی",
            code="528",
            field="مهندسی کامپیوتر",
            credits=3,
            capacity=30,
            professor_id=2,
            day_of_week="دوشنبه",
            start_time=time(9, 0),
            end_time=time(11, 0)
        )

        self.course_repository.add(another_course)

        existing_enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=4,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(existing_enrollment)

        with self.assertRaises(ScheduleConflictError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=2
            )

        self.assertEqual(len(self.enrollment_repository.enrollments), 1)


    def test_register_student_credit_limit_exceeded(self):
        self.enrollment_service.max_credits = 5

        another_course = Course(
            id=4,
            name="برنامه نویسی",
            code="528",
            field="مهندسی کامپیوتر",
            credits=3,
            capacity=30,
            professor_id=2,
            day_of_week="سه شنبه",
            start_time=time(10, 0),
            end_time=time(12, 0)
        )

        self.course_repository.add(another_course)

        existing_enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=4,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(existing_enrollment)

        with self.assertRaises(CreditLimitExceededError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=2
            )

        self.assertEqual(len(self.enrollment_repository.enrollments), 1)


    def test_register_student_already_passed_course(self):
        existing_enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.CANCELLED
        )

        self.enrollment_repository.add(existing_enrollment)

        grade = Grade(
            id=1,
            enrollment_id=1,
            score=15,
            status=GradeStatus.FINALIZED
        )

        self.grade_repository.grades.append(grade)

        with self.assertRaises(DuplicateEnrollmentError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=3,
                enrollment_id=2
            )

        self.assertEqual(len(self.enrollment_repository.enrollments), 1)


    def test_register_student_after_registration_finalized(self):
        existing_enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.ACTIVE
        )

        self.enrollment_repository.add(existing_enrollment)

        with self.assertRaises(RegistrationAlreadyFinalizedError):
            self.enrollment_service.register_student_in_course(
                student_id=1,
                course_id=4,
                enrollment_id=2
            )

        self.assertEqual(len(self.enrollment_repository.enrollments), 1)


    def test_finalize_registration_minimum_credits_not_met(self):
        enrollment = Enrollment(
            id=1,
            student_id=1,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(enrollment)

        with self.assertRaises(CreditLimitNotMetError):
            self.enrollment_service.finalize_registration(
                student_id=1
            )

        self.assertEqual(
            self.enrollment_repository.enrollments[0].status,
            EnrollmentStatus.DRAFT
        )


    def test_finalize_registration_success(self):
        courses = [
            Course(
                id=course_id,
                name=f"Course {course_id}",
                code=str(course_id),
                field="Computer Engineering",
                credits=3,
                capacity=30,
                professor_id=2,
                day_of_week=day,
                start_time=time(8, 0),
                end_time=time(10, 0)
            )
            for course_id, day in [
                (3, "Monday"),
                (4, "Tuesday"),
                (5, "Wednesday"),
                (6, "Thursday")
            ]
        ]

        for course in courses:
            self.course_repository.add(course)

        for enrollment_id, course in enumerate(courses, start=1):
            self.enrollment_repository.add(
                Enrollment(
                    id=enrollment_id,
                    student_id=1,
                    course_id=course.id,
                    enrollment_date=date.today(),
                    status=EnrollmentStatus.DRAFT
                )
            )

        self.enrollment_service.finalize_registration(student_id=1)

        for enrollment in self.enrollment_repository.enrollments:
            self.assertEqual(
                enrollment.status,
                EnrollmentStatus.ACTIVE
            )