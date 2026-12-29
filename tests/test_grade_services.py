import unittest
from datetime import date

from src.university.domain.entities import (
    Grade,
    GradeStatus,
    Enrollment,
    EnrollmentStatus
)

from src.university.application.services import GradeService

from src.university.domain.exceptions import (
    EnrollmentNotFoundError,
    EnrollmentNotActiveError,
    GradeAlreadyExistsError,
    GradeNotFoundError,
    InvalidGradeError,
    GradeAlreadyFinalizedError
)


class FakeEnrollmentRepository:

    def __init__(self):
        self.enrollments = []

    def add(self, enrollment):
        self.enrollments.append(enrollment)

    def get_by_id(self, enrollment_id):
        for enrollment in self.enrollments:
            if enrollment.id == enrollment_id:
                return enrollment
        return None


class FakeGradeRepository:

    def __init__(self):
        self.grades = []

    def add(self, grade):
        self.grades.append(grade)

    def get_by_enrollment(self, enrollment_id):
        for grade in self.grades:
            if grade.enrollment_id == enrollment_id:
                return grade
        return None

    def get_all(self):
        return self.grades

    def update(self, grade):
        for index, existing_grade in enumerate(self.grades):
            if existing_grade.id == grade.id:
                self.grades[index] = grade
                return


class TestGradeService(unittest.TestCase):

    def setUp(self):
        self.enrollment_repository = FakeEnrollmentRepository()
        self.grade_repository = FakeGradeRepository()

        self.enrollment = Enrollment(
            id=1,
            student_id=10,
            course_id=3,
            enrollment_date=date.today(),
            status=EnrollmentStatus.ACTIVE
        )

        self.enrollment_repository.add(self.enrollment)

        self.grade_service = GradeService(
            grade_repository=self.grade_repository,
            enrollment_repository=self.enrollment_repository
        )

    def test_register_grade_success(self):
        self.grade_service.register_grade(
            enrollment_id=1,
            score=15
        )

        grade = self.grade_repository.get_by_enrollment(1)

        self.assertIsNotNone(grade)
        self.assertEqual(grade.enrollment_id, 1)
        self.assertEqual(grade.score, 15)
        self.assertEqual(grade.status, GradeStatus.PENDING)

    def test_register_grade_enrollment_not_found(self):
        with self.assertRaises(EnrollmentNotFoundError):
            self.grade_service.register_grade(
                enrollment_id=99,
                score=15
            )

        self.assertEqual(len(self.grade_repository.grades), 0)

    def test_register_grade_enrollment_not_active(self):
        self.enrollment.status = EnrollmentStatus.DRAFT

        with self.assertRaises(EnrollmentNotActiveError):
            self.grade_service.register_grade(
                enrollment_id=1,
                score=15
            )

        self.assertEqual(len(self.grade_repository.grades), 0)

    def test_register_grade_invalid_score(self):
        with self.assertRaises(InvalidGradeError):
            self.grade_service.register_grade(
                enrollment_id=1,
                score=25
            )

        self.assertEqual(len(self.grade_repository.grades), 0)

    def test_register_grade_already_exists(self):
        existing_grade = Grade(
            id=1,
            enrollment_id=1,
            score=15,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(existing_grade)

        with self.assertRaises(GradeAlreadyExistsError):
            self.grade_service.register_grade(
                enrollment_id=1,
                score=18
            )

        self.assertEqual(len(self.grade_repository.grades), 1)


    def test_update_grade_success(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=15,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(grade)

        self.grade_service.update_grade(
            enrollment_id=1,
            score=18
        )

        updated_grade = self.grade_repository.get_by_enrollment(1)

        self.assertEqual(updated_grade.score, 18)
        self.assertEqual(updated_grade.status, GradeStatus.PENDING)

    def test_update_grade_not_found(self):
        with self.assertRaises(GradeNotFoundError):
            self.grade_service.update_grade(
                enrollment_id=1,
                score=18
            )

    def test_update_grade_already_finalized(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=15,
            status=GradeStatus.FINALIZED
        )

        self.grade_repository.add(grade)

        with self.assertRaises(GradeAlreadyFinalizedError):
            self.grade_service.update_grade(
                enrollment_id=1,
                score=18
            )

        self.assertEqual(grade.score, 15)

    def test_update_grade_invalid_score(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=15,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(grade)

        with self.assertRaises(InvalidGradeError):
            self.grade_service.update_grade(
                enrollment_id=1,
                score=25
            )

        self.assertEqual(grade.score, 15)


    def test_finalize_grade_success(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=18,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(grade)

        self.grade_service.finalize_grade(
            enrollment_id=1
        )

        updated_grade = self.grade_repository.get_by_enrollment(1)

        self.assertEqual(
            updated_grade.status,
            GradeStatus.FINALIZED
        )

    def test_finalize_grade_not_found(self):
        with self.assertRaises(GradeNotFoundError):
            self.grade_service.finalize_grade(
                enrollment_id=1
            )

    def test_finalize_grade_without_score(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=None,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(grade)

        with self.assertRaises(InvalidGradeError):
            self.grade_service.finalize_grade(
                enrollment_id=1
            )

        self.assertEqual(grade.status, GradeStatus.PENDING)

    def test_finalize_grade_already_finalized(self):
        grade = Grade(
            id=1,
            enrollment_id=1,
            score=18,
            status=GradeStatus.FINALIZED
        )

        self.grade_repository.add(grade)

        with self.assertRaises(GradeAlreadyFinalizedError):
            self.grade_service.finalize_grade(
                enrollment_id=1
            )

        self.assertEqual(grade.score, 18)
