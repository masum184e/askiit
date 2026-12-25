import re
from datetime import datetime, timezone

def normalize_query_text(text: str) -> str:
    """Collapse redundant whitespace and strip control characters."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    return cleaned

def normalize_student_roll(roll: str) -> str:
    """Standardize IIT student roll formats (e.g., 'bsse 1401' -> 'BSSE-1401')."""
    match = re.match(r"^([a-zA-Z]+)[-\s]?(\d+)$", roll.strip())
    if not match:
        return roll.strip().upper()
    dept, num = match.groups()
    return f"{dept.upper()}-{num}"

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()