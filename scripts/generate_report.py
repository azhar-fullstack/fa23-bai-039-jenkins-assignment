"""Build test-report.json from the real pytest JUnit XML output.

Usage: python3 scripts/generate_report.py reports/junit.xml reports/test-report.json
Only the Python standard library is used, so it runs on the agent without the venv.
"""

from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


def parse_junit(path: Path) -> list[dict]:
    root = ET.parse(path).getroot()
    tests = []
    for case in root.iter("testcase"):
        name = case.get("name", "unknown")
        classname = case.get("classname", "")
        result, message = "passed", None
        for tag in ("failure", "error"):
            node = case.find(tag)
            if node is not None:
                result = "failed" if tag == "failure" else "error"
                message = (node.get("message") or "") + "\n" + (node.text or "")
                message = message.strip()[:2000]
                break
        if result == "passed" and case.find("skipped") is not None:
            result = "skipped"
        tests.append(
            {
                "name": f"{classname}::{name}" if classname else name,
                "result": result,
                "duration_seconds": float(case.get("time", 0) or 0),
                "failure_message": message,
            }
        )
    return tests


def main() -> int:
    junit = Path(sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "reports/test-report.json")
    out.parent.mkdir(parents=True, exist_ok=True)

    note = None
    if junit.exists():
        tests = parse_junit(junit)
    else:
        tests = []
        note = f"JUnit file {junit} not found - tests did not run (see console log)."

    passed = sum(t["result"] == "passed" for t in tests)
    failed = sum(t["result"] in ("failed", "error") for t in tests)
    skipped = sum(t["result"] == "skipped" for t in tests)
    total = len(tests)
    overall = "passed" if total > 0 and failed == 0 else "failed"

    report = {
        "student": "Azhar Mehmood",
        "registration_number": "FA23-BAI-039",
        "pipeline": "jenkins",
        "job_name": os.environ.get("JOB_NAME", "local"),
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "build_url": os.environ.get("BUILD_URL"),
        "agent_name": os.environ.get("NODE_NAME", "local"),
        "git_commit": os.environ.get("GIT_COMMIT"),
        "git_branch": os.environ.get("GIT_BRANCH"),
        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "overall_status": overall,
        "tests": tests,
    }
    if note:
        report["note"] = note

    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("total", "passed", "failed", "overall_status")}))
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
