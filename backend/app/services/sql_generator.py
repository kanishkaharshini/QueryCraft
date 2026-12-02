"""
SQL generation dispatcher.

Routes to Gemini AI when configured, or the rule-based fallback generator otherwise.
"""

import logging
import re
from typing import Any, Dict, List, Optional

from app.config import settings
from app.services import gemini_service, schema_service, explanation_service
from app.services.sql_validator import validate_sql
from app.utils.errors import AIServiceError, ValidationError

logger = logging.getLogger(__name__)


# ─── Fallback Generator ───────────────────────────────────────────────────────

class _FallbackPattern:
    """A simple intent → SQL template matcher."""

    def __init__(self, keywords: List[str], template: str, description: str):
        self.keywords = keywords
        self.template = template
        self.description = description

    def matches(self, question: str) -> bool:
        q = question.lower()
        return all(kw in q for kw in self.keywords)

    def build_sql(self, question: str, table_names: List[str]) -> str:
        return self.template


_UNIVERSITY_PATTERNS: List[_FallbackPattern] = [
    _FallbackPattern(
        ["top", "students", "marks"],
        "SELECT s.name, e.marks FROM students s JOIN enrollments e ON s.id = e.student_id ORDER BY e.marks DESC LIMIT 5",
        "Top 5 students by marks",
    ),
    _FallbackPattern(
        ["students", "computer science"],
        "SELECT s.name, s.email, s.cgpa FROM students s JOIN departments d ON s.department_id = d.id WHERE d.name = 'Computer Science'",
        "Students in Computer Science",
    ),
    _FallbackPattern(
        ["count", "students", "department"],
        "SELECT d.name AS department, COUNT(s.id) AS student_count FROM departments d LEFT JOIN students s ON d.id = s.department_id GROUP BY d.name ORDER BY student_count DESC",
        "Student count per department",
    ),
    _FallbackPattern(
        ["count", "students", "course"],
        "SELECT c.course_name, COUNT(e.student_id) AS student_count FROM courses c LEFT JOIN enrollments e ON c.id = e.course_id GROUP BY c.course_name ORDER BY student_count DESC",
        "Student count per course",
    ),
    _FallbackPattern(
        ["students", "enrolled", "computer science"],
        "SELECT DISTINCT s.name, s.email FROM students s JOIN enrollments e ON s.id = e.student_id JOIN courses c ON e.course_id = c.id JOIN departments d ON c.department_id = d.id WHERE d.name = 'Computer Science'",
        "Students enrolled in Computer Science courses",
    ),
    _FallbackPattern(
        ["students", "older than"],
        _extract_age_query := None,
        "Students older than a given age",
    ),
    _FallbackPattern(
        ["all students", ],
        "SELECT id, name, age, email, admission_year, cgpa FROM students ORDER BY name LIMIT 100",
        "All students",
    ),
    _FallbackPattern(
        ["students"],
        "SELECT id, name, age, email, admission_year, cgpa FROM students ORDER BY name LIMIT 100",
        "All students",
    ),
    _FallbackPattern(
        ["departments"],
        "SELECT id, name, building FROM departments ORDER BY name",
        "All departments",
    ),
    _FallbackPattern(
        ["professors"],
        "SELECT p.id, p.name, d.name AS department, p.designation FROM professors p JOIN departments d ON p.department_id = d.id ORDER BY p.name",
        "All professors",
    ),
    _FallbackPattern(
        ["courses"],
        "SELECT c.id, c.course_name, c.credits, d.name AS department, p.name AS professor FROM courses c JOIN departments d ON c.department_id = d.id JOIN professors p ON c.professor_id = p.id ORDER BY c.course_name",
        "All courses",
    ),
    _FallbackPattern(
        ["enrollments"],
        "SELECT e.id, s.name AS student, c.course_name AS course, e.marks, e.semester FROM enrollments e JOIN students s ON e.student_id = s.id JOIN courses c ON e.course_id = c.id ORDER BY e.marks DESC LIMIT 50",
        "Recent enrollments with marks",
    ),
]

_COMPANY_PATTERNS: List[_FallbackPattern] = [
    _FallbackPattern(
        ["highest", "paid"],
        "SELECT name, salary, email FROM employees ORDER BY salary DESC LIMIT 10",
        "Highest paid employees",
    ),
    _FallbackPattern(
        ["employees", "engineering"],
        "SELECT e.name, e.salary, e.email FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name = 'Engineering' ORDER BY e.name",
        "Employees in Engineering",
    ),
    _FallbackPattern(
        ["count", "employees", "department"],
        "SELECT d.name AS department, COUNT(e.id) AS employee_count FROM departments d LEFT JOIN employees e ON d.id = e.department_id GROUP BY d.name ORDER BY employee_count DESC",
        "Employee count per department",
    ),
    _FallbackPattern(
        ["employees", "more than two projects"],
        "SELECT e.name, COUNT(ep.project_id) AS project_count FROM employees e JOIN employee_projects ep ON e.id = ep.employee_id GROUP BY e.id, e.name HAVING project_count > 2 ORDER BY project_count DESC",
        "Employees working on more than 2 projects",
    ),
    _FallbackPattern(
        ["employees", "earning more than"],
        None,  # handled by special case
        "Employees earning above a threshold",
    ),
    _FallbackPattern(
        ["all employees"],
        "SELECT id, name, email, age, salary, joining_date FROM employees ORDER BY name LIMIT 100",
        "All employees",
    ),
    _FallbackPattern(
        ["employees"],
        "SELECT id, name, email, age, salary, joining_date FROM employees ORDER BY name LIMIT 100",
        "All employees",
    ),
    _FallbackPattern(
        ["departments"],
        "SELECT id, name, location FROM departments ORDER BY name",
        "All departments",
    ),
    _FallbackPattern(
        ["projects"],
        "SELECT p.id, p.name, p.budget, p.status, d.name AS department FROM projects p JOIN departments d ON p.department_id = d.id ORDER BY p.name",
        "All projects",
    ),
]


def _fallback_generate(question: str, database_id: str) -> Dict[str, Any]:
    """
    Rule-based SQL generation for demonstration mode.

    Matches the question against known patterns and fills in SQL templates.
    Returns a dict with sql, explanation, mode=fallback.
    """
    q = question.lower()
    patterns = _UNIVERSITY_PATTERNS if database_id == "university" else _COMPANY_PATTERNS

    # Special case: age threshold
    if database_id == "university" and "older than" in q:
        age_match = re.search(r"(\d+)", q)
        age = age_match.group(1) if age_match else "20"
        sql = f"SELECT id, name, age, email, cgpa FROM students WHERE age > {age} ORDER BY age DESC"
        return {
            "sql": sql,
            "explanation": f"This query retrieves students who are older than {age} years.",
            "mode": "fallback",
            "warnings": ["Demo Mode: This result uses a predefined template."],
        }

    # Special case: salary threshold
    if database_id == "company" and ("earning more than" in q or "salary" in q and "more than" in q):
        salary_match = re.search(r"(\d+)", q)
        salary = salary_match.group(1) if salary_match else "50000"
        sql = f"SELECT name, salary, email FROM employees WHERE salary > {salary} ORDER BY salary DESC"
        return {
            "sql": sql,
            "explanation": f"This query retrieves employees with a salary greater than {salary}.",
            "mode": "fallback",
            "warnings": ["Demo Mode: This result uses a predefined template."],
        }

    for pattern in patterns:
        if pattern.matches(question) and pattern.template:
            return {
                "sql": pattern.template,
                "explanation": f"This is a demonstration query that shows: {pattern.description}.",
                "mode": "fallback",
                "warnings": [
                    "Demo Mode: Running without an AI API key. "
                    "Only a limited set of questions are supported in this mode."
                ],
            }

    # Generic fallback: show main table
    main_table = "students" if database_id == "university" else "employees"
    return {
        "sql": f"SELECT * FROM {main_table} LIMIT 10",
        "explanation": (
            f"Demo Mode could not match your question to a known pattern. "
            f"Showing the first 10 rows of the '{main_table}' table as a default result."
        ),
        "mode": "fallback",
        "warnings": [
            "Demo Mode: Your question was not recognized. Configure a Gemini API key for full natural-language support.",
            f"Showing default query: SELECT * FROM {main_table} LIMIT 10",
        ],
    }


# ─── Main Generator ───────────────────────────────────────────────────────────


def generate(question: str, database_id: str, db_path: str) -> Dict[str, Any]:
    """
    Generate SQL for the given natural-language question.

    Routes to Gemini AI or the fallback generator based on configuration.
    Always validates the generated SQL before returning.

    Returns:
        Dict with keys: sql, explanation, mode, warnings, clarification_required.
    """
    # Build known tables for validation
    try:
        tables = schema_service.get_tables(db_path)
        known_tables = set(t.lower() for t in tables)
        schema_context = schema_service.get_schema_context_for_ai(db_path)
    except Exception as exc:
        logger.error("Failed to load schema for generation: %s", exc)
        known_tables = set()
        schema_context = "Schema unavailable."

    if settings.ai_enabled:
        try:
            result = gemini_service.generate_sql(
                question=question,
                schema_context=schema_context,
                api_key=settings.gemini_api_key,
                model_name=settings.gemini_model,
            )
            result["mode"] = "ai"

            if result.get("clarification_required") or not result.get("sql"):
                return result

            # Validate AI output before returning
            try:
                result["sql"] = validate_sql(result["sql"], known_tables, settings.max_query_rows)
            except ValidationError as ve:
                logger.warning("AI generated invalid SQL: %s", ve)
                result["warnings"] = result.get("warnings", []) + [
                    f"Generated SQL was adjusted for safety: {str(ve)}"
                ]

            # Build explanation from the actual SQL if AI didn't provide one
            if not result.get("explanation"):
                result["explanation"] = explanation_service.build_explanation(result["sql"])

            return result

        except AIServiceError as exc:
            logger.warning("AI generation failed, falling back: %s", exc)
            # Fall through to fallback with a warning
            fallback_result = _fallback_generate(question, database_id)
            fallback_result["warnings"] = [
                f"AI service unavailable: {str(exc)}. Using Demo Mode."
            ] + fallback_result.get("warnings", [])
            fallback_result["mode"] = "fallback"
            return _validate_and_return(fallback_result, known_tables)

    # Fallback mode
    result = _fallback_generate(question, database_id)
    return _validate_and_return(result, known_tables)


def _validate_and_return(result: Dict[str, Any], known_tables: set) -> Dict[str, Any]:
    """Validate the SQL in a result dict and return it."""
    sql = result.get("sql", "")
    if sql:
        try:
            result["sql"] = validate_sql(sql, known_tables, settings.max_query_rows)
        except ValidationError as ve:
            logger.error("Fallback SQL failed validation: %s", ve)
            result["warnings"] = result.get("warnings", []) + [str(ve)]
    result.setdefault("clarification_required", False)
    return result
