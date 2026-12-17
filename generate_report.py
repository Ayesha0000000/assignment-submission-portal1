"""Build reports/test-report.json from the real pytest results (reports/junit.xml)."""
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

JUNIT_FILE = os.path.join("reports", "junit.xml")
REPORT_FILE = os.path.join("reports", "test-report.json")


def read_results():
    root = ET.parse(JUNIT_FILE).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    cases = []
    for tc in suite.iter("testcase"):
        if tc.find("failure") is not None or tc.find("error") is not None:
            status = "failed"
        elif tc.find("skipped") is not None:
            status = "skipped"
        else:
            status = "passed"
        cases.append({
            "name": tc.get("name"),
            "class": tc.get("classname"),
            "status": status,
            "time_seconds": float(tc.get("time", 0)),
        })
    return cases


def main():
    os.makedirs("reports", exist_ok=True)
    try:
        cases = read_results()
        error = None
    except (FileNotFoundError, ET.ParseError) as exc:
        cases, error = [], f"Could not read {JUNIT_FILE}: {exc}"

    passed = sum(c["status"] == "passed" for c in cases)
    failed = sum(c["status"] == "failed" for c in cases)
    skipped = sum(c["status"] == "skipped" for c in cases)

    report = {
        "job_name": os.environ.get("JOB_NAME", "local"),
        "build_number": os.environ.get("BUILD_NUMBER", "0"),
        "agent_name": os.environ.get("NODE_NAME", "local"),
        "git_commit": os.environ.get("GIT_COMMIT", "unknown"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "FAILED" if (failed or error) else "PASSED",
        "total": len(cases),
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "tests": cases,
    }
    if error:
        report["error"] = error

    with open(REPORT_FILE, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"Report written to {REPORT_FILE}: {passed} passed, {failed} failed")


if __name__ == "__main__":
    main()
