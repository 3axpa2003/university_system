from src.university.application.services import (
    UserService,
    CourseService,
    EnrollmentService,
    GradeService
)

from src.university.infrastructure.json_repository import (
    JsonUserRepository,
    JsonCourseRepository,
    JsonEnrollmentRepository,
    JsonGradeRepository
)

from src.university.presentation.cli import UniversityCLI


def main():

    # -------------------------
    # Repositories
    # -------------------------

    user_repository = JsonUserRepository(
        "data/users.json"
    )

    course_repository = JsonCourseRepository(
        "data/courses.json"
    )

    enrollment_repository = JsonEnrollmentRepository(
        "data/enrollments.json"
    )

    grade_repository = JsonGradeRepository(
        "data/grades.json"
    )

    # -------------------------
    # Services
    # -------------------------

    user_service = UserService(
        user_repository=user_repository
    )

    course_service = CourseService(
        course_repository=course_repository,
        user_repository=user_repository
    )

    enrollment_service = EnrollmentService(
        enrollment_repository=enrollment_repository,
        course_repository=course_repository,
        user_repository=user_repository,
        grade_repository=grade_repository,
        min_credits=12,
        max_credits=20
    )

    grade_service = GradeService(
        grade_repository=grade_repository,
        enrollment_repository=enrollment_repository
    )

    # -------------------------
    # CLI
    # -------------------------

    cli = UniversityCLI(
        user_service=user_service,
        course_service=course_service,
        enrollment_service=enrollment_service,
        grade_service=grade_service,
        user_repository=user_repository,
        course_repository=course_repository,
        enrollment_repository=enrollment_repository
    )

    cli.run()


if __name__ == "__main__":
    main()