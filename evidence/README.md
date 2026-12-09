# Evidence index — FA23-BAI-039 (captured 9 Dec 2026, PC time, Asia/Karachi)

All files here come from real runs on my PC (Docker Desktop 29.0.1, Jenkins 2.580.3 LTS).

| Requirement | Evidence |
|---|---|
| Task 1: app + 3 tests run locally | task1-pytest-local.txt, task1-junit.xml, task1-local-test-report.json, screenshots/20-22 (portal valid / missing reg / invalid URL) |
| Task 3/5.1: separate containers, limits, volumes, network | task5-architecture.txt |
| Task 5.2: built-in executors = 0 | task5-architecture.txt (Jenkins nodes API), screenshots/03 |
| Task 5.3: agent connected | task5-architecture.txt (agent log "Connected"), screenshots/02, 04, 05 |
| Task 5.4: pipeline runs on agent | build-*/console.txt ("Running on fa23-bai-039-linux"), screenshots/09 |
| Task 5.5: agent workspace has job files | task5-architecture.txt (ls of /home/jenkins/agent/workspace/...) |
| Task 5.6: build history + archived artifacts | task5-build-history-and-artifacts.txt, screenshots/06, 13, 16 |
| Task 5.7-5.9: agent stopped, build queued, agent restarted, build ran | task5-queue-demo.txt, build-4-queued-then-ran-after-agent-restart/, screenshots/15 |
| Task 5.10: docker stats | task5-docker-stats.txt |
| Task 6.1: original code, success | build-1-success-original/ (SCM-triggered, commit f0b9426) |
| Task 6.2-6.4: defect, FAILED build, failed report received | build-2-failed-defect/ (commit df1bea3), receiver-report-history/test-report-failed-*.json, screenshots/10-12 |
| Task 6.5-6.6: fix, success, updated report | build-3-success-fixed/ (commit 72ad202), receiver-latest-test-report.json, screenshots/14 |
| Receiver log | receiver-console.log / receiver-console.err.log |

Each build-N folder has: console.txt, build-api.json, stages.json, jenkins-testReport.json, archived-test-report.json (artifact from Jenkins) and received-by-receiver-test-report.json (what the PC receiver saved).
Build 5 was a manual "Build Now" used only to sample docker stats while a build ran.
