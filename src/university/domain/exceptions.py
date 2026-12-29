
class DomainError(Exception):
    pass


class InvalidUserError(DomainError):
    pass


class DuplicateNationalIdError(DomainError):
    pass


class DuplicateEmailError(DomainError):
    pass


class DuplicateStudentNumberError(DomainError):
    pass


class DuplicateProfessorNumberError(DomainError):
    pass


class InvalidCourseError(DomainError):
    pass


class DuplicateCourseCodeError(DomainError):
    pass


class ProfessorScheduleConflictError(DomainError):
    pass


class CourseCapacityExceededError(DomainError):
    pass


class PrerequisiteNotMetError(DomainError):
    pass


class ScheduleConflictError(DomainError):
    pass


class DuplicateEnrollmentError(DomainError):
    pass


class CreditLimitExceededError(DomainError):
    pass


class CreditLimitNotMetError(DomainError):
    pass


class InvalidGradeError(DomainError):
    pass


class GradeAlreadyFinalizedError(DomainError):
    pass

class DuplicateEmailError(DomainError):
    pass

class DuplicateNationalIdError(DomainError):
    pass

class DuplicateStudentNumberError(DomainError):
    pass

class DuplicateProfessorNumberError(DomainError):
    pass

class ProfessorNotFoundError(DomainError):
    pass

class RegistrationAlreadyFinalizedError(Exception):
    pass

class StudentNotFoundError(DomainError):
    pass

class CourseNotFoundError(DomainError):
    pass

class EnrollmentNotFoundError(Exception):
    pass


class EnrollmentNotActiveError(Exception):
    pass


class GradeAlreadyExistsError(Exception):
    pass


class GradeNotFoundError(Exception):
    pass


class InvalidGradeError(Exception):
    pass


class GradeAlreadyFinalizedError(Exception):
    pass