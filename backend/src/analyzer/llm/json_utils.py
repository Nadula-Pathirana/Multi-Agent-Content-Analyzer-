import json
import re
from typing import Any

from pydantic import ValidationError

# Also removes a <think> block that was never closed (cut off by a token limit).
_THINK_RE = re.compile(r"<think>.*?(?:</think>|$)", re.DOTALL | re.IGNORECASE)
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


class JSONExtractionError(ValueError):
    """No usable JSON object was found in the model reply."""


def extract_json(text: str) -> Any:
    """Find the JSON object in a model reply and parse it."""
    cleaned = _THINK_RE.sub("", text).strip()

    fence = _FENCE_RE.search(cleaned)
    if fence:
        cleaned = fence.group(1).strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end <= start:
        raise JSONExtractionError("No JSON object found in the reply.")

    try:
        return json.loads(cleaned[start : end + 1])
    except json.JSONDecodeError as exc:
        raise JSONExtractionError(f"The reply is not valid JSON: {exc}") from exc


def describe_error(exc: ValueError) -> str:
    """Turn an error into one short line that the model can understand and fix."""
    if isinstance(exc, ValidationError):
        parts = [
            f"{'.'.join(str(p) for p in err['loc']) or 'root'}: {err['msg']}"
            for err in exc.errors()
        ]
        return "; ".join(parts)
    return str(exc)
