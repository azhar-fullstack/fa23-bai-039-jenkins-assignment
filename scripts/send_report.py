"""POST the JSON test report to the local report receiver.

Usage: python3 scripts/send_report.py reports/test-report.json http://host.docker.internal:5001/report
"""

from __future__ import annotations

import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def main() -> int:
    report = Path(sys.argv[1] if len(sys.argv) > 1 else "reports/test-report.json")
    url = sys.argv[2] if len(sys.argv) > 2 else "http://host.docker.internal:5001/report"
    if not report.exists():
        print(f"Report {report} not found", file=sys.stderr)
        return 1
    data = report.read_bytes()
    for attempt in range(1, 4):
        req = urllib.request.Request(
            url, data=data, method="POST",
            headers={"Content-Type": "application/json", "User-Agent": "fa23-bai-039-jenkins"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = resp.read().decode("utf-8", "replace")
                print(f"Sent report to {url} -> HTTP {resp.status}")
                print(body)
                return 0
        except (urllib.error.URLError, OSError) as exc:
            print(f"Attempt {attempt}: could not reach {url}: {exc}", file=sys.stderr)
            time.sleep(3)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
