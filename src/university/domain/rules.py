import re
from src.university.domain.entities import User, Student, Professor , Course,Grade,GradeStatus
from src.university.domain.exceptions import *
from src.university.domain.entities import Course




class UserRules:

    @staticmethod
    def validate_user(user: User):

        if not user.first_name or not user.first_name.strip():
            raise InvalidUserError("First name is required")

        if not user.last_name or not user.last_name.strip():
            raise InvalidUserError("Last name is required")

        if not user.email or not user.email.strip():
            raise InvalidUserError("Email is required")

        email_pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

        if not re.match(email_pattern, user.email):
            raise InvalidUserError("Invalid email format")

        if not user.national_id or not user.national_id.isdigit() or len(user.national_id) != 10:
            raise InvalidUserError("National ID must contain 10 digits")

    @staticmethod
    def check_unique_national_id(national_id, users):
        if any(user.national_id == national_id for user in users):
            raise DuplicateNationalIdError("National ID already exists")

    @staticmethod
    def check_unique_email(email, users):
        if any(user.email.lower() == email.lower() for user in users):
            raise DuplicateEmailError("Email already exists")

    @staticmethod
    def check_unique_student_number(student_number, students):
        if any(s.student_number == student_number for s in students):
            raise DuplicateStudentNumberError("Student number already exists")

    @staticmethod
    def check_unique_professor_number(professor_number, professors):
        if any(p.professor_number == professor_number for p in professors):
            raise DuplicateProfessorNumberError("Professor number already exists")

class CourseRules:

    @staticmethod
    def validate_course(course: Course):
        if not course.name or not course.name.strip():
            raise InvalidCourseError("Course name is required")

        if not course.code or not course.code.strip():
            raise InvalidCourseError("Course code is required")

        if not course.professor_id:
            raise InvalidCourseError("Professor is required")

        if course.credits <= 0:
            raise InvalidCourseError("Credits must be greater than zero")

        if course.capacity <= 0:
            raise InvalidCourseError("Capacity must be greater than zero")

        if course.id in course.prerequisites:
            raise InvalidCourseError("A course cannot be its own prerequisite")

        if course.end_time <= course.start_time:
            raise InvalidCourseError("End time must be after start time")

    @staticmethod
    def check_unique_course_code(course_code: str, courses: list[Course]):
        if any(course.code.lower() == course_code.lower() for course in courses):
            raise DuplicateCourseCodeError("Course code already exists")

    @staticmethod
    def check_professor_schedule(course: Course, courses: list[Course]):
        for existing_course in courses:

            if existing_course.professor_id != course.professor_id:
                continue

            if existing_course.day_of_week != course.day_of_week:
                continue

            has_overlap = (
                course.start_time < existing_course.end_time
                and existing_course.start_time < course.end_time
            )

            if has_overlap:
                raise ProfessorScheduleConflictError(
                    "Professor already has a course at this time"
                )

class EnrollmentRules:

    @staticmethod
    def check_course_capacity(
        course: Course,
        current_enrollment_count: int
    ):
        if current_enrollment_count >= course.capacity:
            raise CourseCapacityExceededError(
                "Course capacity has been reached"
            )

    @staticmethod
    def check_prerequisites(
        course: Course,
        passed_course_ids: list[int]
    ):
        for prerequisite_id in course.prerequisites:
            if prerequisite_id not in passed_course_ids:
                raise PrerequisiteNotMetError(
                    "Student has not passed all prerequisites"
                )

    @staticmethod
    def check_schedule_conflict(
        course: Course,
        enrolled_courses: list[Course]
    ):
        for enrolled_course in enrolled_courses:

            if course.day_of_week != enrolled_course.day_of_week:
                continue

            has_overlap = (
                course.start_time < enrolled_course.end_time
                and enrolled_course.start_time < course.end_time
            )

            if has_overlap:
                raise ScheduleConflictError(
                    "Course schedule conflicts with an enrolled course"
                )

    @staticmethod
    def check_duplicate_enrollment(
        course_id: int,
        enrolled_course_ids: list[int]
    ):
        if course_id in enrolled_course_ids:
            raise DuplicateEnrollmentError(
                "Student has already enrolled in this course"
            )

    @staticmethod
    def check_credit_limit(
        current_credits: int,
        new_course_credits: int,
        max_credits: int
    ):
        total_credits = current_credits + new_course_credits

        if total_credits > max_credits:
            raise CreditLimitExceededError(
                "Maximum credit limit exceeded"
            )

    @staticmethod
    def check_minimum_credits(
        current_credits: int,
        min_credits: int
    ):
        if current_credits < min_credits:
            raise CreditLimitNotMetError(
                "Minimum credit limit not met"
            )


class GradeRules:

    @staticmethod
    def validate_score(score: float | None):
        if score is not None and not 0 <= score <= 20:
            raise InvalidGradeError(
                "Grade must be between 0 and 20"
            )

    @staticmethod
    def check_grade_is_editable(grade: Grade):
        if grade.status == GradeStatus.FINALIZED:
            raise GradeAlreadyFinalizedError(
                "Finalized grade cannot be changed"
            )

    @staticmethod
    def check_grade_can_be_finalized(grade: Grade):
        if grade.score is None:
            raise InvalidGradeError(
                "Grade cannot be finalized without a score"
            )

        if grade.status == GradeStatus.FINALIZED:
            raise GradeAlreadyFinalizedError(
                "Grade is already finalized"
            )

    @staticmethod
    def is_passed(grade: Grade) -> bool:
        return (
            grade.status == GradeStatus.FINALIZED
            and grade.score is not None
            and grade.score >= 10
        )