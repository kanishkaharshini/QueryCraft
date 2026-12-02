"""
Google Gemini AI integration for natural-language to SQL generation.

Uses the official google-genai Python SDK.
The API key is read exclusively from the backend environment – never exposed.
"""

import json
import logging
import re
from typing import Any, Dict, Optional

from app.utils.errors import AIServiceError

logger = logging.getLogger(__name__)

_SYSTEM_INSTRUCTION = """You are an expert SQLite query generator.

Convert the user's natural-language question into a valid SQLite SELECT query using ONLY the supplied database schema.

Rules:
1. Use only existing tables and columns from the schema provided.
2. Never invent table or column names.
3. Generate exactly ONE read-only SELECT query.
4. Use appropriate JOINs when data from multiple tables is needed.
5. Use correct aggregate functions (COUNT, SUM, AVG, MAX, MIN) when requested.
6. Use GROUP BY when aggregating.
7. Use ORDER BY appropriately when ranking or sorting is requested.
8. Use LIMIT where appropriate to avoid huge result sets.
9. Avoid unnecessary SELECT * when specific columns are clearly requested.
10. NEVER generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, REPLACE, ATTACH, DETACH, PRAGMA, or any other modifying statement.
11. If the question is ambiguous, make a reasonable interpretation and note it in warnings.
12. Do NOT wrap SQL in markdown code fences or backticks.
13. Return ONLY valid JSON matching the specified schema below. No other text.

Response JSON schema:
{
  "sql": "<single valid SQLite SELECT query, no markdown>",
  "explanation": "<plain-English explanation of what the query does, one paragraph>",
  "warnings": ["<optional warning strings>"],
  "clarification_required": false
}

If you cannot generate a valid query, return:
{
  "sql": "",
  "explanation": "<explanation of why a query could not be generated>",
  "warnings": ["<reason>"],
  "clarification_required": true
}"""


def _build_user_prompt(question: str, schema_context: str) -> str:
    return f"""Database schema:
{schema_context}

User question: {question}

Generate the SQLite SELECT query and explanation as JSON."""


def _extract_json(text: str) -> Dict[str, Any]:
    """Extract JSON from the model response, tolerating markdown code fences."""
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`").strip()
    return json.loads(cleaned)


def generate_sql(
    question: str,
    schema_context: str,
    api_key: str,
    model_name: str,
) -> Dict[str, Any]:
    """
    Call the Gemini API to generate SQL from a natural-language question.

    Args:
        question: The user's natural-language question.
        schema_context: Compact schema string from schema_service.
        api_key: Gemini API key (read from environment, never logged).
        model_name: Gemini model identifier.

    Returns:
        Dict with keys: sql, explanation, warnings, clarification_required.

    Raises:
        AIServiceError: On API or parsing failures.
    """
    try:
        import google.genai as genai
        from google.genai import types as genai_types
    except ImportError as exc:
        raise AIServiceError(
            "Google Gen AI SDK is not installed. Run: pip install google-genai"
        ) from exc

    try:
        client = genai.Client(api_key=api_key)
        user_prompt = _build_user_prompt(question, schema_context)

        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=genai_types.GenerateContentConfig(
                system_instruction=_SYSTEM_INSTRUCTION,
                temperature=0.1,
                max_output_tokens=1024,
            ),
        )

        raw_text = response.text
        if not raw_text:
            raise AIServiceError("Gemini returned an empty response.")

        result = _extract_json(raw_text)

        # Normalize the result to ensure required keys are present
        return {
            "sql": result.get("sql", ""),
            "explanation": result.get("explanation", ""),
            "warnings": result.get("warnings", []),
            "clarification_required": result.get("clarification_required", False),
        }

    except AIServiceError:
        raise
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse Gemini JSON response: %s", exc)
        raise AIServiceError(
            "AI service returned an unexpected response format. Please try again."
        ) from exc
    except Exception as exc:
        error_str = str(exc)
        # Map known API errors to friendly messages – never expose credentials
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
            raise AIServiceError(
                "AI service rate limit reached. Please wait a moment and try again."
            ) from exc
        if "403" in error_str or "API_KEY_INVALID" in error_str:
            raise AIServiceError(
                "AI service authentication failed. Check that your API key is valid."
            ) from exc
        if "timeout" in error_str.lower() or "deadline" in error_str.lower():
            raise AIServiceError(
                "AI service request timed out. Please try again."
            ) from exc
        logger.error("Gemini API error: %s", error_str)
        raise AIServiceError(
            "AI service is temporarily unavailable. Please try again later."
        ) from exc
