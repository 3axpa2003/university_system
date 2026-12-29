from src.university.domain.entities import *
from src.university.domain.rules import UserRules,CourseRules,EnrollmentRules,GradeRules
from src.university.domain.exceptions import *
from .interfaces import UserRepository,CourseRepository,EnrollmentRepository,GradeRepository
from datetime import date

class UserService:

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def register_user(self, user: User) -> None:

        UserRules.validate_user(user)
        existing_user = self.user_repository.get_by_email(user.email)

        if existing_user is not None:
            raise DuplicateEmailError("Email already exists")

        
        existing_user = self.user_repository.get_by_national_id(
            user.national_id
        )

        if existing_user is not None:
            raise DuplicateNationalIdError("National ID already exists")

        
        if isinstance(user, Student):
            if self.user_repository.get_by_student_number(user.student_number):
                raise DuplicateStudentNumberError(
                    "Student number already exists"
                )

        elif isinstance(user, Professor):
            if self.user_repository.get_by_professor_number(user.professor_number):
                raise DuplicateProfessorNumberError(
                    "Professor number already exists"
                )

        
        self.user_repository.add(user)


class CourseService:

    def __init__(
        self,
        course_repository: CourseRepository,
        user_repository: UserRepository
    ):
        self.course_repository = course_repository
        self.user_repository = user_repository

    def register_course(self, course: Course) -> None:

        CourseRules.validate_course(course)

        courses = self.course_repository.get_all()
        CourseRules.check_unique_course_code(course.code, courses)

        professor = self.user_repository.get_by_id(course.professor_id)

        if not isinstance(professor, Professor):
            raise ProfessorNotFoundError("Professor not found")

        CourseRules.check_professor_schedule(course, courses)

        self.course_repository.add(course)




class EnrollmentService:

    def __init__(
        self,
        enrollment_repository: EnrollmentRepository,
        course_repository: CourseRepository,
        user_repository: UserRepository,
        grade_repository: GradeRepository,
        min_credits: int,
        max_credits: int
    ):
        self.enrollment_repository = enrollment_repository
        self.course_repository = course_repository
        self.user_repository = user_repository
        self.grade_repository = grade_repository
        self.min_credits = min_credits
        self.max_credits = max_credits

    def register_student_in_course(
        self,
        student_id: int,
        course_id: int,
        enrollment_id: int
    ) -> None:

        # 1. Check student
        student = self.user_repository.get_by_id(student_id)

        if not isinstance(student, Student):
            raise StudentNotFoundError("Student not found")

        # 2. Check course
        course = self.course_repository.get_by_id(course_id)

        if course is None:
            raise CourseNotFoundError("Course not found")

        enrollments = self.enrollment_repository.get_by_student(student_id)

        if any(
            enrollment.status == EnrollmentStatus.ACTIVE
            for enrollment in enrollments
        ):
            raise RegistrationAlreadyFinalizedError(
                "Registration has already been finalized"
            )

        current_enrollments = [
            enrollment
            for enrollment in enrollments
            if enrollment.status in (
                EnrollmentStatus.DRAFT,
                EnrollmentStatus.ACTIVE
            )
        ]

        enrolled_course_ids = [
            enrollment.course_id
            for enrollment in current_enrollments
        ]

        EnrollmentRules.check_duplicate_enrollment(
            course_id,
            enrolled_course_ids
        )

        enrolled_courses = []

        for enrollment in current_enrollments:
            enrolled_course = self.course_repository.get_by_id(
                enrollment.course_id
            )

            if enrolled_course is not None:
                enrolled_courses.append(enrolled_course)

        course_enrollments = self.enrollment_repository.get_by_course(
            course_id
        )

        current_enrollment_count = sum(
            enrollment.status in (
                EnrollmentStatus.DRAFT,
                EnrollmentStatus.ACTIVE
            )
            for enrollment in course_enrollments
        )

        EnrollmentRules.check_course_capacity(
            course,
            current_enrollment_count
        )

        passed_course_ids = []

        for enrollment in enrollments:
            grade = self.grade_repository.get_by_enrollment(
                enrollment.id
            )

            if grade and GradeRules.is_passed(grade):
                passed_course_ids.append(enrollment.course_id)

        if course_id in passed_course_ids:
            raise DuplicateEnrollmentError(
                "Student has already passed this course"
            )

        EnrollmentRules.check_prerequisites(
            course,
            passed_course_ids
        )

        EnrollmentRules.check_schedule_conflict(
            course,
            enrolled_courses
        )

        current_credits = sum(
            enrolled_course.credits
            for enrolled_course in enrolled_courses
        )

        EnrollmentRules.check_credit_limit(
            current_credits,
            course.credits,
            self.max_credits
        )

        enrollment = Enrollment(
            id=enrollment_id,
            student_id=student_id,
            course_id=course_id,
            enrollment_date=date.today(),
            status=EnrollmentStatus.DRAFT
        )

        self.enrollment_repository.add(enrollment)

    def finalize_registration(self, student_id: int) -> None:

        student = self.user_repository.get_by_id(student_id)

        if not isinstance(student, Student):
            raise StudentNotFoundError("Student not found")

        enrollments = self.enrollment_repository.get_by_student(student_id)

        draft_enrollments = [
            enrollment
            for enrollment in enrollments
            if enrollment.status == EnrollmentStatus.DRAFT
        ]

        if not draft_enrollments:
            raise ValueError("No draft enrollments found")

        total_credits = 0

        for enrollment in draft_enrollments:
            course = self.course_repository.get_by_id(
                enrollment.course_id
            )

            if course is not None:
                total_credits += course.credits

        EnrollmentRules.check_minimum_credits(
            total_credits,
            self.min_credits
        )

        enrollment_ids = [
            enrollment.id
            for enrollment in draft_enrollments
        ]

        self.enrollment_repository.update_statuses(
            enrollment_ids,
            EnrollmentStatus.ACTIVE
        )



class GradeService:

    def __init__(
        self,
        grade_repository,
        enrollment_repository
    ):
        self.grade_repository = grade_repository
        self.enrollment_repository = enrollment_repository

    def register_grade(
        self,
        enrollment_id: int,
        score: float
    ) -> None:

        enrollment = self.enrollment_repository.get_by_id(
            enrollment_id
        )

        if enrollment is None:
            raise EnrollmentNotFoundError(
                "Enrollment not found"
            )

        if enrollment.status != EnrollmentStatus.ACTIVE:
            raise EnrollmentNotActiveError(
                "Grade can only be registered for active enrollment"
            )

        existing_grade = self.grade_repository.get_by_enrollment(
            enrollment_id
        )

        if existing_grade is not None:
            raise GradeAlreadyExistsError(
                "Grade already exists for this enrollment"
            )

        GradeRules.validate_score(score)

        grade = Grade(
            id=self._generate_grade_id(),
            enrollment_id=enrollment_id,
            score=score,
            status=GradeStatus.PENDING
        )

        self.grade_repository.add(grade)

    def update_grade(
        self,
        enrollment_id: int,
        score: float
    ) -> None:

        grade = self.grade_repository.get_by_enrollment(
            enrollment_id
        )

        if grade is None:
            raise GradeNotFoundError(
                "Grade not found"
            )

        GradeRules.check_grade_is_editable(grade)
        GradeRules.validate_score(score)

        grade.score = score

        self.grade_repository.update(grade)

    def finalize_grade(
        self,
        enrollment_id: int
    ) -> None:

        grade = self.grade_repository.get_by_enrollment(
            enrollment_id
        )

        if grade is None:
            raise GradeNotFoundError(
                "Grade not found"
            )

        GradeRules.check_grade_can_be_finalized(grade)

        grade.status = GradeStatus.FINALIZED

        self.grade_repository.update(grade)

    def _generate_grade_id(self) -> int:
        grades = self.grade_repository.get_all()

        if not grades:
            return 1

        return max(grade.id for grade in grades) + 1