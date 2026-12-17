"""Validation rules for the Assignment Submission Portal."""
import re
from urllib.parse import urlparse

REQUIRED_FIELDS = {
    "student_name": "Student name",
    "registration_no": "Registration number",
    "assignment_title": "Assignment title",
    "submission_url": "Submission URL",
}

REG_PATTERN = re.compile(r"^[A-Za-z]{2}\d{2}-[A-Za-z]{3}-\d{3}$")


def is_valid_url(url: str) -> bool:
    """A valid submission URL must be http(s) and have a host name."""
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and " " not in url.strip()


def validate_submission(data: dict) -> list:
    """Return a list of error messages. Empty list means the submission is valid."""
    errors = []
    for field, label in REQUIRED_FIELDS.items():
        if not (data.get(field) or "").strip():
            errors.append(f"{label} is required.")

    reg = (data.get("registration_no") or "").strip()
    if reg and not REG_PATTERN.match(reg):
        errors.append("Registration number must look like FA23-BSE-032.")

    url = (data.get("submission_url") or "").strip()
    if url and not is_valid_url(url):
        errors.append("Submission URL must be a valid http:// or https:// link.")
    return errors
