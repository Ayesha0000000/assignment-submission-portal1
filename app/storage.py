"""Simple JSON-file storage for submissions."""
import json
import os
from datetime import datetime


class SubmissionStore:
    def __init__(self, path: str):
        self.path = path
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)

    def all(self) -> list:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as fh:
            try:
                return json.load(fh)
            except json.JSONDecodeError:
                return []

    def add(self, data: dict) -> dict:
        record = {
            "student_name": data["student_name"].strip(),
            "registration_no": data["registration_no"].strip().upper(),
            "assignment_title": data["assignment_title"].strip(),
            "submission_url": data["submission_url"].strip(),
            "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        records = self.all()
        records.append(record)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(records, fh, indent=2)
        return record
