from src.university.domain.entities import *
from src.university.application.services import *

class FakeUserRepository:

    def __init__(self):
        self.users = []

    def add(self, user):
        self.users.append(user)

    def get_by_email(self, email):
        for user in self.users:
            if user.email.lower() == email.lower():
                return user
        return None

    def get_by_national_id(self, national_id):
        for user in self.users:
            if user.national_id == national_id:
                return user
        return None

    def get_by_student_number(self, student_number):
        for user in self.users:
            if isinstance(user, Student) and user.student_number == student_number:
                return user
        return None

    def get_by_professor_number(self, professor_number):
        for user in self.users:
            if isinstance(user, Professor) and user.professor_number == professor_number:
                return user
        return None


import unittest

class TestUserService(unittest.TestCase):

    def setUp(self):
        self.repository = FakeUserRepository()
        self.service = UserService(self.repository)


    def test_register_student_success(self):
        student = Student(
           id=1,
           first_name="زهرا",
           last_name="محرم زاده",
           email="zahra82mhrmzadh@gmail.com",
           student_number="123",
           major="مهندسی کامپیوتر",
           national_id="4271649007"
        )

        self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], student)

    def test_register_user_duplicate_email(self):
        first_student = Student(
            id=2,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        second_student = Student(
            id=3,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            student_number="756",
            major="مهندسی مکانیک",
            national_id="9871649007"
        )

        self.repository.add(first_student)

        with self.assertRaises(DuplicateEmailError):
            self.service.register_user(second_student)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], first_student)


    def test_register_user_duplicate_national_id(self):
        first_student = Student(
            id=2,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        second_student = Student(
            id=3,
            first_name="sara",
            last_name="ahmadi",
            email="sara@example.com",
            student_number="789",
            major="مهندسی کامپیوتر",
            national_id="4271659007"
        )

        self.repository.add(first_student)

        with self.assertRaises(DuplicateNationalIdError):
            self.service.register_user(second_student)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], first_student)

    def test_register_user_duplicate_student_number(self):
        first_student = Student(
            id=2,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        second_student = Student(
            id=3,
            first_name="sara",
            last_name="ahmadi",
            email="sara@example.com",
            student_number="654",
            major="مهندسی کامپیوتر",
            national_id="4271659008"
        )

        self.repository.add(first_student)

        with self.assertRaises(DuplicateStudentNumberError):
            self.service.register_user(second_student)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], first_student)


    def test_register_user_duplicate_professor_number(self):
        first_professor = Professor(
            id=2,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            professor_number="654",
            national_id="4271659007",
            department="کامپیوتر"
        )

        second_professor = Professor(
            id=3,
            first_name="ali",
            last_name="abdi",
            email="ali112@example.com",
            professor_number="654",
            national_id="4271649007",
            department="برق"
        )

        self.repository.add(first_professor)

        with self.assertRaises(DuplicateProfessorNumberError):
            self.service.register_user(second_professor)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], first_professor)

    def test_register_user_empty_first_name(self):
        student = Student(
            id=4,
            first_name="",
            last_name="abdi",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        with self.assertRaises(InvalidUserError):
            self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 0)

    def test_register_user_empty_last_name(self):
        student = Student(
            id=4,
            first_name="ali",
            last_name="",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        with self.assertRaises(InvalidUserError):
            self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 0)

    def test_register_user_empty_email(self):
        student = Student(
            id=4,
            first_name="ali",
            last_name="abdi",
            email="",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        with self.assertRaises(InvalidUserError):
            self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 0)


    def test_register_user_invalid_email(self):
        student = Student(
            id=4,
            first_name="ali",
            last_name="abdi",
            email="invalid-email",
            student_number="654",
            major="مهندسی برق",
            national_id="4271659007"
        )

        with self.assertRaises(InvalidUserError):
            self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 0)


    def test_register_user_empty_national_id(self):
        student = Student(
            id=4,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            student_number="654",
            major="مهندسی برق",
            national_id=""
        )

        with self.assertRaises(InvalidUserError):
            self.service.register_user(student)

        self.assertEqual(len(self.repository.users), 0)


    def test_register_professor_success(self):
        professor = Professor(
            id=2,
            first_name="ali",
            last_name="abdi",
            email="ali@example.com",
            professor_number="654",
            national_id="4271659007",
            department="کامپیوتر"
        )

        self.service.register_user(professor)

        self.assertEqual(len(self.repository.users), 1)
        self.assertIs(self.repository.users[0], professor)