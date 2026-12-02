"""SQLAlchemy declarative models for University and Company databases."""

from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, relationship


# ─── Shared Base ─────────────────────────────────────────────────────────────


class UniversityBase(DeclarativeBase):
    pass


class CompanyBase(DeclarativeBase):
    pass


# ─── University Models ────────────────────────────────────────────────────────


class UniDepartment(UniversityBase):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    building = Column(String(100))

    students = relationship("UniStudent", back_populates="department")
    professors = relationship("UniProfessor", back_populates="department")
    courses = relationship("UniCourse", back_populates="department")


class UniStudent(UniversityBase):
    __tablename__ = "students"
    __table_args__ = (UniqueConstraint("email"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer)
    email = Column(String(150), unique=True)
    department_id = Column(Integer, ForeignKey("departments.id"))
    admission_year = Column(Integer)
    cgpa = Column(Float)

    department = relationship("UniDepartment", back_populates="students")
    enrollments = relationship("UniEnrollment", back_populates="student")


class UniProfessor(UniversityBase):
    __tablename__ = "professors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"))
    designation = Column(String(100))

    department = relationship("UniDepartment", back_populates="professors")
    courses = relationship("UniCourse", back_populates="professor")


class UniCourse(UniversityBase):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_name = Column(String(150), nullable=False)
    credits = Column(Integer)
    department_id = Column(Integer, ForeignKey("departments.id"))
    professor_id = Column(Integer, ForeignKey("professors.id"))

    department = relationship("UniDepartment", back_populates="courses")
    professor = relationship("UniProfessor", back_populates="courses")
    enrollments = relationship("UniEnrollment", back_populates="course")


class UniEnrollment(UniversityBase):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    marks = Column(Float)
    semester = Column(Integer)
    academic_year = Column(String(10))

    student = relationship("UniStudent", back_populates="enrollments")
    course = relationship("UniCourse", back_populates="enrollments")


# ─── Company Models ───────────────────────────────────────────────────────────


class CompanyDepartment(CompanyBase):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    location = Column(String(100))

    employees = relationship("CompanyEmployee", back_populates="department")
    projects = relationship("CompanyProject", back_populates="department")


class CompanyEmployee(CompanyBase):
    __tablename__ = "employees"
    __table_args__ = (UniqueConstraint("email"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True)
    age = Column(Integer)
    salary = Column(Float)
    department_id = Column(Integer, ForeignKey("departments.id"))
    joining_date = Column(String(20))

    department = relationship("CompanyDepartment", back_populates="employees")
    assignments = relationship("EmployeeProject", back_populates="employee")


class CompanyProject(CompanyBase):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    budget = Column(Float)
    department_id = Column(Integer, ForeignKey("departments.id"))
    status = Column(String(50))

    department = relationship("CompanyDepartment", back_populates="projects")
    assignments = relationship("EmployeeProject", back_populates="project")


class EmployeeProject(CompanyBase):
    __tablename__ = "employee_projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    project_id = Column(Integer, ForeignKey("projects.id"))
    role = Column(String(100))

    employee = relationship("CompanyEmployee", back_populates="assignments")
    project = relationship("CompanyProject", back_populates="assignments")
