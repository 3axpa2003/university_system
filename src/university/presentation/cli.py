from datetime import time

from src.university.domain.entities import Student, Professor, Course


class UniversityCLI:

    def __init__(
        self,
        user_service,
        course_service,
        enrollment_service,
        grade_service,
        user_repository,
        course_repository,
        enrollment_repository
    ):
        self.user_service = user_service
        self.course_service = course_service
        self.enrollment_service = enrollment_service
        self.grade_service = grade_service

        self.user_repository = user_repository
        self.course_repository = course_repository
        self.enrollment_repository = enrollment_repository

    # -------------------------
    # Main menu
    # -------------------------

    def run(self):
        while True:
            print("\n===== University System =====")
            print("1. User Management")
            print("2. Course Management")
            print("3. Enrollment Management")
            print("4. Grade Management")
            print("0. Exit")

            choice = input("Choose an option: ")

            if choice == "1":
                self.user_menu()

            elif choice == "2":
                self.course_menu()

            elif choice == "3":
                self.enrollment_menu()

            elif choice == "4":
                self.grade_menu()

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Invalid option.")

    # -------------------------
    # User menu
    # -------------------------

    def user_menu(self):
        while True:
            print("\n===== User Management =====")
            print("1. Register Student")
            print("2. Register Professor")
            print("3. Show Users")
            print("0. Back")

            choice = input("Choose an option: ")

            if choice == "1":
                self.register_student()

            elif choice == "2":
                self.register_professor()

            elif choice == "3":
                self.show_users()

            elif choice == "0":
                break

            else:
                print("Invalid option.")

    def register_student(self):
        try:
            student = Student(
                id=self._next_user_id(),
                first_name=input("First name: "),
                last_name=input("Last name: "),
                email=input("Email: "),
                national_id=input("National ID: "),
                student_number=input("Student number: "),
                major=input("Major: ")
            )

            self.user_service.register_user(student)
            print("Student registered successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def register_professor(self):
        try:
            professor = Professor(
                id=self._next_user_id(),
                first_name=input("First name: "),
                last_name=input("Last name: "),
                email=input("Email: "),
                national_id=input("National ID: "),
                professor_number=input("Professor number: "),
                department=input("Department: ")
            )

            self.user_service.register_user(professor)
            print("Professor registered successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def show_users(self):
        users = self.user_repository.get_all()

        if not users:
            print("No users found.")
            return

        for user in users:
            print(
                f"ID: {user.id} | "
                f"Name: {user.first_name} {user.last_name} | "
                f"Email: {user.email} | "
                f"Type: {type(user).__name__}"
            )

    # -------------------------
    # Course menu
    # -------------------------

    def course_menu(self):
        while True:
            print("\n===== Course Management =====")
            print("1. Register Course")
            print("2. Show Courses")
            print("0. Back")

            choice = input("Choose an option: ")

            if choice == "1":
                self.register_course()

            elif choice == "2":
                self.show_courses()

            elif choice == "0":
                break

            else:
                print("Invalid option.")

    def register_course(self):
        try:
            course = Course(
                id=self._next_course_id(),
                name=input("Course name: "),
                code=input("Course code: "),
                field=input("Field: "),
                credits=int(input("Credits: ")),
                capacity=int(input("Capacity: ")),
                professor_id=int(input("Professor ID: ")),
                prerequisites=self._read_prerequisites(),
                day_of_week=input("Day of week: "),
                start_time=self._read_time("Start time (HH:MM): "),
                end_time=self._read_time("End time (HH:MM): ")
            )

            self.course_service.register_course(course)
            print("Course registered successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def show_courses(self):
        courses = self.course_repository.get_all()

        if not courses:
            print("No courses found.")
            return

        for course in courses:
            print(
                f"ID: {course.id} | "
                f"Name: {course.name} | "
                f"Code: {course.code} | "
                f"Credits: {course.credits} | "
                f"Professor ID: {course.professor_id}"
            )

    # -------------------------
    # Enrollment menu
    # -------------------------

    def enrollment_menu(self):
        while True:
            print("\n===== Enrollment Management =====")
            print("1. Register Student in Course")
            print("2. Finalize Registration")
            print("0. Back")

            choice = input("Choose an option: ")

            if choice == "1":
                self.register_student_in_course()

            elif choice == "2":
                self.finalize_registration()

            elif choice == "0":
                break

            else:
                print("Invalid option.")

    def register_student_in_course(self):
        try:
            student_id = int(input("Student ID: "))
            course_id = int(input("Course ID: "))

            enrollment_id = self._next_enrollment_id()

            self.enrollment_service.register_student_in_course(
                student_id=student_id,
                course_id=course_id,
                enrollment_id=enrollment_id
            )

            print("Enrollment created successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def finalize_registration(self):
        try:
            student_id = int(input("Student ID: "))

            self.enrollment_service.finalize_registration(student_id)

            print("Registration finalized successfully.")

        except Exception as error:
            print(f"Error: {error}")

    # -------------------------
    # Grade menu
    # -------------------------

    def grade_menu(self):
        while True:
            print("\n===== Grade Management =====")
            print("1. Register Grade")
            print("2. Update Grade")
            print("3. Finalize Grade")
            print("0. Back")

            choice = input("Choose an option: ")

            if choice == "1":
                self.register_grade()

            elif choice == "2":
                self.update_grade()

            elif choice == "3":
                self.finalize_grade()

            elif choice == "0":
                break

            else:
                print("Invalid option.")

    def register_grade(self):
        try:
            enrollment_id = int(input("Enrollment ID: "))
            score = float(input("Score: "))

            self.grade_service.register_grade(enrollment_id, score)

            print("Grade registered successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def update_grade(self):
        try:
            enrollment_id = int(input("Enrollment ID: "))
            score = float(input("New score: "))

            self.grade_service.update_grade(enrollment_id, score)

            print("Grade updated successfully.")

        except Exception as error:
            print(f"Error: {error}")

    def finalize_grade(self):
        try:
            enrollment_id = int(input("Enrollment ID: "))

            self.grade_service.finalize_grade(enrollment_id)

            print("Grade finalized successfully.")

        except Exception as error:
            print(f"Error: {error}")

    # -------------------------
    # Helper methods
    # -------------------------

    def _next_user_id(self):
        users = self.user_repository.get_all()

        if not users:
            return 1

        return max(user.id for user in users) + 1

    def _next_course_id(self):
        courses = self.course_repository.get_all()

        if not courses:
            return 1

        return max(course.id for course in courses) + 1

    def _next_enrollment_id(self):
        all_enrollments = []

        for user in self.user_repository.get_all():
            if isinstance(user, Student):
                all_enrollments.extend(
                    self.enrollment_repository.get_by_student(user.id)
                )

        if not all_enrollments:
            return 1

        return max(e.id for e in all_enrollments) + 1

    @staticmethod
    def _read_time(prompt):
        return time.fromisoformat(input(prompt))

    @staticmethod
    def _read_prerequisites():
        raw = input("Prerequisite course IDs (comma separated, empty if none): ")

        if not raw.strip():
            return []

        return [
            int(course_id.strip())
            for course_id in raw.split(",")
        ]