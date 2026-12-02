"""Idempotent database seeding for University and Company sample databases."""

import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.database.connection import get_company_engine, get_university_engine
from app.database.models import (
    CompanyDepartment,
    CompanyEmployee,
    CompanyProject,
    EmployeeProject,
    UniCourse,
    UniDepartment,
    UniEnrollment,
    UniProfessor,
    UniStudent,
)

logger = logging.getLogger(__name__)


# ─── University Seed Data ─────────────────────────────────────────────────────

UNIVERSITY_DEPARTMENTS = [
    {"name": "Computer Science", "building": "Tech Hall"},
    {"name": "Mathematics", "building": "Science Block"},
    {"name": "Physics", "building": "Science Block"},
    {"name": "English Literature", "building": "Arts Building"},
    {"name": "Business Administration", "building": "Commerce Center"},
]

UNIVERSITY_PROFESSORS = [
    {"name": "Dr. Alan Turing", "department_id": 1, "designation": "Professor"},
    {"name": "Dr. Grace Hopper", "department_id": 1, "designation": "Associate Professor"},
    {"name": "Dr. Carl Gauss", "department_id": 2, "designation": "Professor"},
    {"name": "Dr. Emmy Noether", "department_id": 2, "designation": "Professor"},
    {"name": "Dr. Richard Feynman", "department_id": 3, "designation": "Professor"},
    {"name": "Dr. Marie Curie", "department_id": 3, "designation": "Associate Professor"},
    {"name": "Dr. Virginia Woolf", "department_id": 4, "designation": "Associate Professor"},
    {"name": "Dr. Peter Drucker", "department_id": 5, "designation": "Professor"},
]

UNIVERSITY_COURSES = [
    {"course_name": "Introduction to Programming", "credits": 4, "department_id": 1, "professor_id": 1},
    {"course_name": "Data Structures and Algorithms", "credits": 4, "department_id": 1, "professor_id": 1},
    {"course_name": "Database Systems", "credits": 3, "department_id": 1, "professor_id": 2},
    {"course_name": "Computer Networks", "credits": 3, "department_id": 1, "professor_id": 2},
    {"course_name": "Linear Algebra", "credits": 3, "department_id": 2, "professor_id": 3},
    {"course_name": "Calculus II", "credits": 3, "department_id": 2, "professor_id": 4},
    {"course_name": "Discrete Mathematics", "credits": 3, "department_id": 2, "professor_id": 3},
    {"course_name": "Classical Mechanics", "credits": 4, "department_id": 3, "professor_id": 5},
    {"course_name": "Quantum Physics", "credits": 4, "department_id": 3, "professor_id": 6},
    {"course_name": "Modern Literature", "credits": 3, "department_id": 4, "professor_id": 7},
    {"course_name": "Business Strategy", "credits": 3, "department_id": 5, "professor_id": 8},
    {"course_name": "Marketing Fundamentals", "credits": 3, "department_id": 5, "professor_id": 8},
]

UNIVERSITY_STUDENTS = [
    {"name": "Alice Johnson", "age": 20, "email": "alice.j@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 3.8},
    {"name": "Bob Smith", "age": 22, "email": "bob.s@university.edu", "department_id": 1, "admission_year": 2021, "cgpa": 3.2},
    {"name": "Carol White", "age": 19, "email": "carol.w@university.edu", "department_id": 2, "admission_year": 2023, "cgpa": 3.9},
    {"name": "David Brown", "age": 21, "email": "david.b@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 2.9},
    {"name": "Emma Davis", "age": 20, "email": "emma.d@university.edu", "department_id": 3, "admission_year": 2022, "cgpa": 3.6},
    {"name": "Frank Miller", "age": 23, "email": "frank.m@university.edu", "department_id": 5, "admission_year": 2020, "cgpa": 3.1},
    {"name": "Grace Wilson", "age": 19, "email": "grace.w@university.edu", "department_id": 4, "admission_year": 2023, "cgpa": 3.7},
    {"name": "Henry Moore", "age": 21, "email": "henry.m@university.edu", "department_id": 2, "admission_year": 2022, "cgpa": 3.4},
    {"name": "Iris Taylor", "age": 20, "email": "iris.t@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 3.5},
    {"name": "James Anderson", "age": 22, "email": "james.a@university.edu", "department_id": 3, "admission_year": 2021, "cgpa": 2.8},
    {"name": "Kate Thomas", "age": 21, "email": "kate.t@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 3.9},
    {"name": "Leo Jackson", "age": 20, "email": "leo.j@university.edu", "department_id": 5, "admission_year": 2022, "cgpa": 3.3},
    {"name": "Mia Harris", "age": 19, "email": "mia.h@university.edu", "department_id": 2, "admission_year": 2023, "cgpa": 3.8},
    {"name": "Noah Martin", "age": 22, "email": "noah.m@university.edu", "department_id": 1, "admission_year": 2021, "cgpa": 2.7},
    {"name": "Olivia Lee", "age": 20, "email": "olivia.l@university.edu", "department_id": 4, "admission_year": 2022, "cgpa": 3.6},
    {"name": "Paul Walker", "age": 23, "email": "paul.w@university.edu", "department_id": 3, "admission_year": 2020, "cgpa": 3.0},
    {"name": "Quinn Hall", "age": 19, "email": "quinn.h@university.edu", "department_id": 1, "admission_year": 2023, "cgpa": 3.7},
    {"name": "Rachel Allen", "age": 21, "email": "rachel.a@university.edu", "department_id": 2, "admission_year": 2022, "cgpa": 3.5},
    {"name": "Sam Young", "age": 20, "email": "sam.y@university.edu", "department_id": 5, "admission_year": 2022, "cgpa": 3.2},
    {"name": "Tina King", "age": 22, "email": "tina.k@university.edu", "department_id": 1, "admission_year": 2021, "cgpa": 3.8},
    {"name": "Uma Scott", "age": 21, "email": "uma.s@university.edu", "department_id": 3, "admission_year": 2022, "cgpa": 3.4},
    {"name": "Victor Green", "age": 20, "email": "victor.g@university.edu", "department_id": 4, "admission_year": 2022, "cgpa": 3.1},
    {"name": "Wendy Adams", "age": 19, "email": "wendy.a@university.edu", "department_id": 2, "admission_year": 2023, "cgpa": 3.9},
    {"name": "Xavier Baker", "age": 22, "email": "xavier.b@university.edu", "department_id": 1, "admission_year": 2021, "cgpa": 3.0},
    {"name": "Yara Nelson", "age": 20, "email": "yara.n@university.edu", "department_id": 5, "admission_year": 2022, "cgpa": 3.6},
    {"name": "Zoe Carter", "age": 21, "email": "zoe.c@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 3.3},
    {"name": "Aaron Mitchell", "age": 23, "email": "aaron.m@university.edu", "department_id": 3, "admission_year": 2020, "cgpa": 2.6},
    {"name": "Beth Perez", "age": 19, "email": "beth.p@university.edu", "department_id": 4, "admission_year": 2023, "cgpa": 3.8},
    {"name": "Carlos Rivera", "age": 21, "email": "carlos.r@university.edu", "department_id": 2, "admission_year": 2022, "cgpa": 3.5},
    {"name": "Diana Evans", "age": 20, "email": "diana.e@university.edu", "department_id": 1, "admission_year": 2022, "cgpa": 3.7},
]

UNIVERSITY_ENROLLMENTS = [
    # Alice - CS
    {"student_id": 1, "course_id": 1, "marks": 88.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 1, "course_id": 2, "marks": 91.0, "semester": 2, "academic_year": "2022-23"},
    {"student_id": 1, "course_id": 3, "marks": 85.0, "semester": 3, "academic_year": "2023-24"},
    # Bob - CS
    {"student_id": 2, "course_id": 1, "marks": 72.0, "semester": 1, "academic_year": "2021-22"},
    {"student_id": 2, "course_id": 2, "marks": 68.0, "semester": 2, "academic_year": "2021-22"},
    # Carol - Math
    {"student_id": 3, "course_id": 5, "marks": 95.0, "semester": 1, "academic_year": "2023-24"},
    {"student_id": 3, "course_id": 6, "marks": 92.0, "semester": 1, "academic_year": "2023-24"},
    {"student_id": 3, "course_id": 7, "marks": 90.0, "semester": 2, "academic_year": "2023-24"},
    # David - CS
    {"student_id": 4, "course_id": 1, "marks": 65.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 4, "course_id": 3, "marks": 70.0, "semester": 2, "academic_year": "2022-23"},
    # Emma - Physics
    {"student_id": 5, "course_id": 8, "marks": 82.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 5, "course_id": 9, "marks": 79.0, "semester": 2, "academic_year": "2022-23"},
    # Frank - Business
    {"student_id": 6, "course_id": 11, "marks": 75.0, "semester": 1, "academic_year": "2020-21"},
    {"student_id": 6, "course_id": 12, "marks": 78.0, "semester": 2, "academic_year": "2020-21"},
    # Grace - English
    {"student_id": 7, "course_id": 10, "marks": 88.0, "semester": 1, "academic_year": "2023-24"},
    # Henry - Math
    {"student_id": 8, "course_id": 5, "marks": 80.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 8, "course_id": 6, "marks": 76.0, "semester": 2, "academic_year": "2022-23"},
    # Iris - CS
    {"student_id": 9, "course_id": 1, "marks": 83.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 9, "course_id": 4, "marks": 87.0, "semester": 2, "academic_year": "2022-23"},
    # James - Physics
    {"student_id": 10, "course_id": 8, "marks": 61.0, "semester": 1, "academic_year": "2021-22"},
    # Kate - CS
    {"student_id": 11, "course_id": 1, "marks": 94.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 11, "course_id": 2, "marks": 96.0, "semester": 2, "academic_year": "2022-23"},
    {"student_id": 11, "course_id": 3, "marks": 93.0, "semester": 3, "academic_year": "2023-24"},
    # Leo - Business
    {"student_id": 12, "course_id": 11, "marks": 71.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 12, "course_id": 12, "marks": 74.0, "semester": 2, "academic_year": "2022-23"},
    # Mia - Math
    {"student_id": 13, "course_id": 5, "marks": 90.0, "semester": 1, "academic_year": "2023-24"},
    {"student_id": 13, "course_id": 7, "marks": 88.0, "semester": 2, "academic_year": "2023-24"},
    # Noah - CS
    {"student_id": 14, "course_id": 1, "marks": 58.0, "semester": 1, "academic_year": "2021-22"},
    {"student_id": 14, "course_id": 2, "marks": 62.0, "semester": 2, "academic_year": "2021-22"},
    # Olivia - English
    {"student_id": 15, "course_id": 10, "marks": 84.0, "semester": 1, "academic_year": "2022-23"},
    # Paul - Physics
    {"student_id": 16, "course_id": 8, "marks": 67.0, "semester": 1, "academic_year": "2020-21"},
    {"student_id": 16, "course_id": 9, "marks": 70.0, "semester": 2, "academic_year": "2020-21"},
    # Quinn - CS
    {"student_id": 17, "course_id": 1, "marks": 86.0, "semester": 1, "academic_year": "2023-24"},
    # Rachel - Math
    {"student_id": 18, "course_id": 5, "marks": 79.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 18, "course_id": 6, "marks": 82.0, "semester": 2, "academic_year": "2022-23"},
    # Sam - Business
    {"student_id": 19, "course_id": 11, "marks": 69.0, "semester": 1, "academic_year": "2022-23"},
    # Tina - CS
    {"student_id": 20, "course_id": 1, "marks": 91.0, "semester": 1, "academic_year": "2021-22"},
    {"student_id": 20, "course_id": 3, "marks": 89.0, "semester": 2, "academic_year": "2021-22"},
    # Uma - Physics
    {"student_id": 21, "course_id": 8, "marks": 77.0, "semester": 1, "academic_year": "2022-23"},
    # Victor - English
    {"student_id": 22, "course_id": 10, "marks": 73.0, "semester": 1, "academic_year": "2022-23"},
    # Wendy - Math
    {"student_id": 23, "course_id": 5, "marks": 93.0, "semester": 1, "academic_year": "2023-24"},
    # Xavier - CS
    {"student_id": 24, "course_id": 2, "marks": 66.0, "semester": 1, "academic_year": "2021-22"},
    {"student_id": 24, "course_id": 4, "marks": 71.0, "semester": 2, "academic_year": "2021-22"},
    # Yara - Business
    {"student_id": 25, "course_id": 11, "marks": 80.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 25, "course_id": 12, "marks": 83.0, "semester": 2, "academic_year": "2022-23"},
    # Zoe - CS
    {"student_id": 26, "course_id": 1, "marks": 75.0, "semester": 1, "academic_year": "2022-23"},
    # Aaron - Physics
    {"student_id": 27, "course_id": 9, "marks": 55.0, "semester": 1, "academic_year": "2020-21"},
    # Beth - English
    {"student_id": 28, "course_id": 10, "marks": 90.0, "semester": 1, "academic_year": "2023-24"},
    # Carlos - Math
    {"student_id": 29, "course_id": 5, "marks": 81.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 29, "course_id": 7, "marks": 78.0, "semester": 2, "academic_year": "2022-23"},
    # Diana - CS
    {"student_id": 30, "course_id": 1, "marks": 87.0, "semester": 1, "academic_year": "2022-23"},
    {"student_id": 30, "course_id": 2, "marks": 89.0, "semester": 2, "academic_year": "2022-23"},
]


# ─── Company Seed Data ────────────────────────────────────────────────────────

COMPANY_DEPARTMENTS = [
    {"name": "Engineering", "location": "San Francisco"},
    {"name": "Marketing", "location": "New York"},
    {"name": "Finance", "location": "Chicago"},
    {"name": "Human Resources", "location": "Austin"},
    {"name": "Product Management", "location": "Seattle"},
]

COMPANY_EMPLOYEES = [
    {"name": "Liam Chen", "email": "liam.chen@company.com", "age": 32, "salary": 95000, "department_id": 1, "joining_date": "2020-03-15"},
    {"name": "Sophia Patel", "email": "sophia.patel@company.com", "age": 28, "salary": 85000, "department_id": 1, "joining_date": "2021-07-01"},
    {"name": "Marcus Williams", "email": "marcus.w@company.com", "age": 35, "salary": 110000, "department_id": 1, "joining_date": "2019-01-10"},
    {"name": "Priya Sharma", "email": "priya.s@company.com", "age": 30, "salary": 92000, "department_id": 1, "joining_date": "2020-08-20"},
    {"name": "Jake Thompson", "email": "jake.t@company.com", "age": 27, "salary": 78000, "department_id": 1, "joining_date": "2022-04-05"},
    {"name": "Amelia Rodriguez", "email": "amelia.r@company.com", "age": 33, "salary": 88000, "department_id": 1, "joining_date": "2020-11-15"},
    {"name": "Daniel Kim", "email": "daniel.k@company.com", "age": 29, "salary": 82000, "department_id": 2, "joining_date": "2021-02-28"},
    {"name": "Emily Johnson", "email": "emily.j@company.com", "age": 31, "salary": 76000, "department_id": 2, "joining_date": "2020-06-01"},
    {"name": "Chris Martinez", "email": "chris.m@company.com", "age": 26, "salary": 65000, "department_id": 2, "joining_date": "2023-01-15"},
    {"name": "Sarah Brown", "email": "sarah.b@company.com", "age": 34, "salary": 94000, "department_id": 2, "joining_date": "2018-09-10"},
    {"name": "Kevin Lee", "email": "kevin.l@company.com", "age": 38, "salary": 125000, "department_id": 3, "joining_date": "2017-04-20"},
    {"name": "Jennifer Davis", "email": "jennifer.d@company.com", "age": 36, "salary": 115000, "department_id": 3, "joining_date": "2018-07-01"},
    {"name": "Robert Wilson", "email": "robert.w@company.com", "age": 42, "salary": 135000, "department_id": 3, "joining_date": "2015-02-14"},
    {"name": "Lisa Taylor", "email": "lisa.t@company.com", "age": 29, "salary": 82000, "department_id": 3, "joining_date": "2021-10-01"},
    {"name": "Michael Anderson", "email": "michael.a@company.com", "age": 45, "salary": 150000, "department_id": 3, "joining_date": "2013-06-30"},
    {"name": "Ashley Thomas", "email": "ashley.t@company.com", "age": 31, "salary": 68000, "department_id": 4, "joining_date": "2020-05-20"},
    {"name": "Brandon Jackson", "email": "brandon.j@company.com", "age": 28, "salary": 62000, "department_id": 4, "joining_date": "2022-08-15"},
    {"name": "Melissa Harris", "email": "melissa.h@company.com", "age": 37, "salary": 85000, "department_id": 4, "joining_date": "2017-11-01"},
    {"name": "Tyler Clark", "email": "tyler.c@company.com", "age": 25, "salary": 58000, "department_id": 4, "joining_date": "2023-03-01"},
    {"name": "Amanda Lewis", "email": "amanda.l@company.com", "age": 33, "salary": 72000, "department_id": 4, "joining_date": "2019-09-15"},
    {"name": "Nathan Robinson", "email": "nathan.r@company.com", "age": 34, "salary": 105000, "department_id": 5, "joining_date": "2019-04-01"},
    {"name": "Victoria Walker", "email": "victoria.w@company.com", "age": 31, "salary": 98000, "department_id": 5, "joining_date": "2020-12-10"},
    {"name": "Justin Hall", "email": "justin.h@company.com", "age": 29, "salary": 90000, "department_id": 5, "joining_date": "2021-06-01"},
    {"name": "Brittany Allen", "email": "brittany.a@company.com", "age": 32, "salary": 95000, "department_id": 5, "joining_date": "2020-02-28"},
    {"name": "Aaron Young", "email": "aaron.y@company.com", "age": 27, "salary": 80000, "department_id": 5, "joining_date": "2022-09-01"},
    {"name": "Heather King", "email": "heather.k@company.com", "age": 40, "salary": 118000, "department_id": 1, "joining_date": "2016-01-15"},
    {"name": "Patrick Wright", "email": "patrick.w@company.com", "age": 35, "salary": 102000, "department_id": 1, "joining_date": "2018-05-20"},
    {"name": "Stephanie Scott", "email": "stephanie.s@company.com", "age": 30, "salary": 88000, "department_id": 2, "joining_date": "2021-03-10"},
    {"name": "Gregory Green", "email": "gregory.g@company.com", "age": 44, "salary": 142000, "department_id": 3, "joining_date": "2014-08-01"},
    {"name": "Rebecca Adams", "email": "rebecca.a@company.com", "age": 38, "salary": 97000, "department_id": 5, "joining_date": "2017-07-15"},
]

COMPANY_PROJECTS = [
    {"name": "Platform Rewrite", "budget": 500000, "department_id": 1, "status": "active"},
    {"name": "Mobile App v2", "budget": 300000, "department_id": 1, "status": "active"},
    {"name": "API Modernization", "budget": 200000, "department_id": 1, "status": "completed"},
    {"name": "Brand Refresh", "budget": 150000, "department_id": 2, "status": "active"},
    {"name": "Q4 Campaign", "budget": 250000, "department_id": 2, "status": "completed"},
    {"name": "Annual Audit", "budget": 80000, "department_id": 3, "status": "active"},
    {"name": "Cost Reduction Initiative", "budget": 120000, "department_id": 3, "status": "active"},
    {"name": "Hiring Drive 2024", "budget": 60000, "department_id": 4, "status": "active"},
    {"name": "Employee Wellness Program", "budget": 45000, "department_id": 4, "status": "completed"},
    {"name": "Product Roadmap 2025", "budget": 90000, "department_id": 5, "status": "active"},
]

COMPANY_EMPLOYEE_PROJECTS = [
    # Engineering on Platform Rewrite
    {"employee_id": 1, "project_id": 1, "role": "Tech Lead"},
    {"employee_id": 2, "project_id": 1, "role": "Backend Engineer"},
    {"employee_id": 3, "project_id": 1, "role": "Architect"},
    {"employee_id": 4, "project_id": 1, "role": "Frontend Engineer"},
    {"employee_id": 5, "project_id": 1, "role": "QA Engineer"},
    # Engineering on Mobile App
    {"employee_id": 2, "project_id": 2, "role": "Mobile Lead"},
    {"employee_id": 4, "project_id": 2, "role": "iOS Developer"},
    {"employee_id": 6, "project_id": 2, "role": "Android Developer"},
    {"employee_id": 26, "project_id": 2, "role": "DevOps"},
    # Engineering on API Modernization
    {"employee_id": 1, "project_id": 3, "role": "Backend Lead"},
    {"employee_id": 3, "project_id": 3, "role": "API Designer"},
    {"employee_id": 27, "project_id": 3, "role": "Integration Engineer"},
    # Marketing on Brand Refresh
    {"employee_id": 7, "project_id": 4, "role": "Creative Director"},
    {"employee_id": 8, "project_id": 4, "role": "Designer"},
    {"employee_id": 10, "project_id": 4, "role": "Brand Strategist"},
    {"employee_id": 28, "project_id": 4, "role": "Content Writer"},
    # Marketing on Q4 Campaign
    {"employee_id": 7, "project_id": 5, "role": "Campaign Manager"},
    {"employee_id": 9, "project_id": 5, "role": "Digital Marketer"},
    {"employee_id": 10, "project_id": 5, "role": "Analytics"},
    # Finance on Annual Audit
    {"employee_id": 11, "project_id": 6, "role": "Lead Auditor"},
    {"employee_id": 12, "project_id": 6, "role": "Financial Analyst"},
    {"employee_id": 13, "project_id": 6, "role": "Controller"},
    {"employee_id": 29, "project_id": 6, "role": "Tax Specialist"},
    # Finance on Cost Reduction
    {"employee_id": 13, "project_id": 7, "role": "Project Lead"},
    {"employee_id": 15, "project_id": 7, "role": "CFO Sponsor"},
    {"employee_id": 14, "project_id": 7, "role": "Analyst"},
    # HR on Hiring Drive
    {"employee_id": 16, "project_id": 8, "role": "Recruiter"},
    {"employee_id": 18, "project_id": 8, "role": "HR Manager"},
    {"employee_id": 20, "project_id": 8, "role": "Coordinator"},
    # HR on Wellness Program
    {"employee_id": 17, "project_id": 9, "role": "Program Lead"},
    {"employee_id": 19, "project_id": 9, "role": "Wellness Coach"},
    # Product on Roadmap
    {"employee_id": 21, "project_id": 10, "role": "Product Lead"},
    {"employee_id": 22, "project_id": 10, "role": "Senior PM"},
    {"employee_id": 23, "project_id": 10, "role": "PM"},
    {"employee_id": 24, "project_id": 10, "role": "PM"},
    {"employee_id": 25, "project_id": 10, "role": "Associate PM"},
    {"employee_id": 30, "project_id": 10, "role": "Strategy Lead"},
    # Cross-department
    {"employee_id": 5, "project_id": 10, "role": "Tech Advisor"},
    {"employee_id": 21, "project_id": 1, "role": "Product Owner"},
    {"employee_id": 7, "project_id": 2, "role": "Marketing Advisor"},
    {"employee_id": 11, "project_id": 7, "role": "Finance Advisor"},
    {"employee_id": 18, "project_id": 8, "role": "HR Lead"},
    {"employee_id": 22, "project_id": 2, "role": "PM"},
    {"employee_id": 23, "project_id": 1, "role": "Associate PM"},
    {"employee_id": 26, "project_id": 1, "role": "Infrastructure Lead"},
    {"employee_id": 27, "project_id": 2, "role": "Backend Support"},
    {"employee_id": 6, "project_id": 3, "role": "Security Engineer"},
    {"employee_id": 24, "project_id": 5, "role": "PM Support"},
    {"employee_id": 25, "project_id": 4, "role": "PM Support"},
]


# ─── Seeding Functions ────────────────────────────────────────────────────────


def seed_university(db_path: str) -> None:
    """Create and seed the University database if it does not exist."""
    path = Path(db_path)
    if path.exists():
        logger.info("University database already exists, skipping seed.")
        return

    logger.info("Creating and seeding University database...")
    path.parent.mkdir(parents=True, exist_ok=True)

    from app.database.connection import get_university_engine
    from sqlalchemy.orm import Session

    engine = get_university_engine(db_path)
    with Session(engine) as session:
        for d in UNIVERSITY_DEPARTMENTS:
            session.add(UniDepartment(**d))
        session.flush()
        for p in UNIVERSITY_PROFESSORS:
            session.add(UniProfessor(**p))
        session.flush()
        for c in UNIVERSITY_COURSES:
            session.add(UniCourse(**c))
        session.flush()
        for s in UNIVERSITY_STUDENTS:
            session.add(UniStudent(**s))
        session.flush()
        for e in UNIVERSITY_ENROLLMENTS:
            session.add(UniEnrollment(**e))
        session.commit()
    logger.info("University database seeded successfully.")


def seed_company(db_path: str) -> None:
    """Create and seed the Company database if it does not exist."""
    path = Path(db_path)
    if path.exists():
        logger.info("Company database already exists, skipping seed.")
        return

    logger.info("Creating and seeding Company database...")
    path.parent.mkdir(parents=True, exist_ok=True)

    from app.database.connection import get_company_engine
    from sqlalchemy.orm import Session

    engine = get_company_engine(db_path)
    with Session(engine) as session:
        for d in COMPANY_DEPARTMENTS:
            session.add(CompanyDepartment(**d))
        session.flush()
        for e in COMPANY_EMPLOYEES:
            session.add(CompanyEmployee(**e))
        session.flush()
        for p in COMPANY_PROJECTS:
            session.add(CompanyProject(**p))
        session.flush()
        for ep in COMPANY_EMPLOYEE_PROJECTS:
            session.add(EmployeeProject(**ep))
        session.commit()
    logger.info("Company database seeded successfully.")


def ensure_databases(university_db_path: str, company_db_path: str) -> None:
    """Idempotently initialize both sample databases."""
    seed_university(university_db_path)
    seed_company(company_db_path)
