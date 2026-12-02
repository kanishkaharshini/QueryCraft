"""
SQL explanation service.

Builds a plain-English, clause-by-clause explanation of a SELECT query
by parsing it with SQLGlot and inspecting the AST.
"""

import logging
from typing import List, Optional

import sqlglot
import sqlglot.expressions as exp

logger = logging.getLogger(__name__)


def _describe_select(select_node: exp.Select) -> Optional[str]:
    cols = select_node.expressions
    if not cols:
        return None
    names = []
    for c in cols:
        if isinstance(c, exp.Star):
            names.append("all columns")
        elif isinstance(c, exp.Alias):
            names.append(f'"{c.alias}" (alias for {c.this.sql()})')
        else:
            names.append(f'"{c.sql()}"')
    if len(names) == 1 and names[0] == "all columns":
        return "SELECT: Retrieves every column from the result set."
    return f"SELECT: Retrieves the following columns: {', '.join(names)}."


def _describe_from(select_node: exp.Select) -> Optional[str]:
    from_clause = select_node.find(exp.From)
    if not from_clause:
        return None
    table = from_clause.find(exp.Table)
    if table:
        return f"FROM: Reads data from the \"{table.name}\" table."
    return None


def _describe_joins(select_node: exp.Select) -> List[str]:
    descriptions = []
    for join in select_node.find_all(exp.Join):
        kind = join.args.get("kind", "INNER").upper() if join.args.get("kind") else "INNER"
        table = join.find(exp.Table)
        on_clause = join.args.get("on")
        table_name = table.name if table else "unknown"
        if on_clause:
            descriptions.append(
                f"JOIN ({kind}): Combines rows from \"{table_name}\" where {on_clause.sql()}."
            )
        else:
            descriptions.append(f"JOIN ({kind}): Combines rows from \"{table_name}\".")
    return descriptions


def _describe_where(select_node: exp.Select) -> Optional[str]:
    where = select_node.find(exp.Where)
    if not where:
        return None
    return f"WHERE: Filters rows where {where.this.sql()}."


def _describe_group_by(select_node: exp.Select) -> Optional[str]:
    group = select_node.find(exp.Group)
    if not group:
        return None
    cols = [e.sql() for e in group.expressions]
    return f"GROUP BY: Groups the results by {', '.join(cols)} so aggregate functions operate per group."


def _describe_having(select_node: exp.Select) -> Optional[str]:
    having = select_node.find(exp.Having)
    if not having:
        return None
    return f"HAVING: Filters the grouped results where {having.this.sql()}."


def _describe_order_by(select_node: exp.Select) -> Optional[str]:
    order = select_node.find(exp.Order)
    if not order:
        return None
    parts = []
    for ordered in order.expressions:
        direction = "descending" if ordered.args.get("desc") else "ascending"
        parts.append(f"{ordered.this.sql()} ({direction})")
    return f"ORDER BY: Sorts the results by {', '.join(parts)}."


def _describe_limit(select_node: exp.Select) -> Optional[str]:
    limit = select_node.find(exp.Limit)
    if not limit:
        return None
    n = limit.this.sql()
    return f"LIMIT: Returns at most {n} row(s)."


def build_explanation(sql: str) -> str:
    """
    Parse SQL and return a clause-by-clause plain-English explanation.

    Returns a markdown-formatted string.
    """
    try:
        statements = sqlglot.parse(sql.strip(), dialect="sqlite")
        if not statements:
            return "Could not parse the query for explanation."

        statement = statements[0]
        # Unwrap CTE
        if isinstance(statement, exp.With):
            select_node = statement.this
        else:
            select_node = statement

        if not isinstance(select_node, exp.Select):
            return "This query could not be broken down clause by clause."

        parts = []

        s = _describe_select(select_node)
        if s:
            parts.append(s)

        f = _describe_from(select_node)
        if f:
            parts.append(f)

        joins = _describe_joins(select_node)
        parts.extend(joins)

        w = _describe_where(select_node)
        if w:
            parts.append(w)

        g = _describe_group_by(select_node)
        if g:
            parts.append(g)

        h = _describe_having(select_node)
        if h:
            parts.append(h)

        o = _describe_order_by(select_node)
        if o:
            parts.append(o)

        li = _describe_limit(select_node)
        if li:
            parts.append(li)

        if not parts:
            return "This is a SELECT query that retrieves data from the database."

        return "\n\n".join(parts)

    except Exception as exc:
        logger.warning("Could not build SQL explanation: %s", exc)
        return "An explanation could not be generated for this query."
