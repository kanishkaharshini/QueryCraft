"""
SQL validation pipeline using SQLGlot.

All SQL must pass this pipeline before execution. The pipeline:
1. Parses the SQL using the SQLite dialect.
2. Rejects parse errors.
3. Rejects multiple statements.
4. Requires the root expression to be SELECT or a CTE wrapping SELECT.
5. Walks the AST for any forbidden expression types.
6. Validates referenced tables against the actual schema.
7. Injects a LIMIT if one is not already present.
"""

import logging
from typing import List, Optional, Set

import sqlglot
import sqlglot.expressions as exp

from app.utils.errors import ValidationError

logger = logging.getLogger(__name__)

# Expression types that are absolutely forbidden
_FORBIDDEN_TYPES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command,       # covers PRAGMA, ATTACH, DETACH
    exp.Transaction,
    exp.Commit,
    exp.Rollback,
    exp.Use,
    exp.Set,           # SET statements
)


def validate_sql(
    sql: str,
    known_tables: Optional[Set[str]] = None,
    max_rows: int = 100,
) -> str:
    """
    Validate and sanitize a SQL string.

    Args:
        sql: Raw SQL string to validate.
        known_tables: Set of table names that exist in the target database.
                      If provided, referenced tables are checked against this set.
        max_rows: Maximum rows to inject as LIMIT if no LIMIT is present.

    Returns:
        Validated (and possibly LIMIT-injected) SQL string.

    Raises:
        ValidationError: If the SQL is unsafe or invalid.
    """
    if not sql or not sql.strip():
        raise ValidationError("SQL query cannot be empty.")

    # 1. Parse
    try:
        statements = sqlglot.parse(sql.strip(), dialect="sqlite", error_level=sqlglot.ErrorLevel.RAISE)
    except sqlglot.errors.ParseError as exc:
        raise ValidationError(f"SQL syntax error: {exc}") from exc

    # 2. Single statement only
    if len(statements) != 1:
        raise ValidationError(
            f"Only a single SQL statement is allowed. Got {len(statements)} statements."
        )

    statement = statements[0]
    if statement is None:
        raise ValidationError("Could not parse SQL statement.")

    # 3. Must be SELECT or CTE-SELECT
    if not _is_select_or_cte(statement):
        raise ValidationError(
            "Only read-only SELECT queries are permitted. "
            "INSERT, UPDATE, DELETE, DROP, CREATE, ALTER, PRAGMA and other "
            "modifying statements are not allowed."
        )

    # 4. Walk AST for forbidden nodes
    for node in statement.walk():
        if isinstance(node, _FORBIDDEN_TYPES):
            raise ValidationError(
                f"Forbidden SQL operation detected: {type(node).__name__}. "
                "Only read-only SELECT queries are permitted."
            )

    # 5. Validate referenced tables (if schema provided)
    if known_tables:
        referenced = _extract_table_names(statement)
        unknown = referenced - known_tables
        if unknown:
            raise ValidationError(
                f"Query references table(s) that do not exist: {', '.join(sorted(unknown))}."
            )

    # 6. Inject LIMIT if missing
    validated_sql = _inject_limit_if_missing(statement, max_rows)

    return validated_sql


def _is_select_or_cte(statement: exp.Expression) -> bool:
    """Return True if the statement is a SELECT or a CTE that ends with SELECT."""
    if isinstance(statement, exp.Select):
        return True
    if isinstance(statement, exp.With):
        # CTE: the final expression must be a SELECT
        return isinstance(statement.this, exp.Select)
    return False


def _extract_table_names(statement: exp.Expression) -> Set[str]:
    """Extract all table names referenced in the statement."""
    names: Set[str] = set()
    for node in statement.walk():
        if isinstance(node, exp.Table):
            if node.name:
                names.add(node.name.lower())
    return names


def _inject_limit_if_missing(statement: exp.Expression, max_rows: int) -> str:
    """Add LIMIT max_rows if the statement has no LIMIT clause."""
    has_limit = False
    for node in statement.walk():
        if isinstance(node, exp.Limit):
            has_limit = True
            break

    if not has_limit and isinstance(statement, exp.Select):
        statement = statement.limit(max_rows)
    elif not has_limit and isinstance(statement, exp.With):
        # Inject limit on the inner SELECT
        inner = statement.this
        if isinstance(inner, exp.Select):
            statement = statement.copy()
            statement.set("this", inner.limit(max_rows))

    return statement.sql(dialect="sqlite")
