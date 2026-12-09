# CSC418 Assignment 3 — Jenkins Pipeline Automation and Controller–Agent Architecture

**Student:** Azhar Mehmood · **Reg. No:** FA23-BAI-039 · **Course:** CSC418 DevOps for Cloud Computing · COMSATS University Islamabad, Attock Campus

This repository reuses the Midterm **Assignment Submission Portal** (Flask app, pytest tests, local report receiver) and runs its CI with **Jenkins** instead of GitHub Actions. Jenkins runs in Docker with a separate **Controller** and **Agent**.

## What is inside

| Path | Purpose |
|------|---------|
| `app.py`, `templates/`, `static/` | Assignment Submission Portal (name, reg. no, title, URL; validation; saved list) |
| `tests/test_portal.py` | The 3 required test cases |
| `receiver/receiver.py` | Local Flask report receiver (runs on the PC, **0.0.0.0:5001**, `POST /report`) |
| `Jenkinsfile` | Declarative pipeline (7 stages, runs on agent label `fa23-bai-039-linux`, SCM polling) |
| `scripts/generate_report.py` | Builds `test-report.json` from the real pytest JUnit XML |
| `scripts/send_report.py` | POSTs the report to `http://host.docker.internal:5001/report` |
| `docker-compose.yml` | Controller + Agent containers, CPU/memory limits, volumes, network |
| `jenkins/controller/` | Controller image: plugins + Configuration as Code (`casc.yaml`) |
| `jenkins/agent/` | Agent image: `jenkins/inbound-agent` + Python 3, pip, venv |
| `DEMO_GUIDE.md` | Step-by-step demo for Tasks 5 and 6 (commands + screenshots to take) |
| `evidence/` | Logs and screenshots from my own runs |

## Architecture

```
 GitHub repo (main) <-- pollSCM H/2 * * * * --+
                                              |
 +---------------------------- Docker network: fa23-bai-039-jenkins-network ----+
 |  fa23-bai-039-jenkins-controller          fa23-bai-039-jenkins-agent          |
 |  jenkins/jenkins:lts-jdk21                jenkins/inbound-agent + python3     |
 |  built-in executors = 0                   node/label fa23-bai-039-linux       |
 |  jobs, queue, history, artifacts          2 executors, runs the pipeline      |
 |  2 CPU / 2 GB                             1.5 CPU / 1 GB                      |
 |  volume fa23-bai-039-jenkins-home         volume fa23-bai-039-agent-workspace |
 +-------------------------------------------------------|-----------------------+
                                                         | POST JSON report
                                                         v
                          Windows PC: receiver/receiver.py on 0.0.0.0:5001
                          (http://host.docker.internal:5001/report)
```

| Resource | Name |
|----------|------|
| Controller container | fa23-bai-039-jenkins-controller |
| Agent container | fa23-bai-039-jenkins-agent |
| Agent node name / label | fa23-bai-039-linux |
| Pipeline job | fa23-bai-039-assignment-pipeline |
| Controller volume | fa23-bai-039-jenkins-home |
| Agent workspace volume | fa23-bai-039-agent-workspace |
| Docker network | fa23-bai-039-jenkins-network |

Note: `jenkins/jenkins:lts-jdk17` stopped receiving updates in March 2026, so the current LTS image `lts-jdk21` is used (and `inbound-agent:latest-jdk21` for the agent).

## Requirements

- Windows 11 + Docker Desktop (WSL 2 backend), running
- Python 3.10+ on the PC (for the app, tests and the receiver)
- Git

## 1. Run the app and tests locally (Task 1)

```powershell
python -m venv .venv
..venvScriptsActivate.ps1
pip install -r requirements.txt
python app.py              # open http://127.0.0.1:5000
python -m pytest           # 3 tests should pass
```

## 2. Start the report receiver (before any build)

```powershell
python receiver/receiver.py      # listens on 0.0.0.0:5001
# health check: http://127.0.0.1:5001/
```

Every report is saved as `test-report.json` (latest) and `report-history/test-report-<status>-<time>.json`. If Windows Firewall asks, allow Python on private networks.

## 3. Start Jenkins (Controller + Agent)

```powershell
copy .env.example .env           # then edit .env and set your own admin password
docker compose up -d --build
docker ps                        # both containers should be Up
```

Open http://localhost:8080 and log in with the user/password from `.env`.

Everything is configured automatically by Configuration as Code (`jenkins/controller/casc.yaml`):

- built-in node executors = **0**
- permanent agent **fa23-bai-039-linux** (label `fa23-bai-039-linux`, 2 executors, remote FS `/home/jenkins/agent`, WebSocket inbound)
- pipeline job **fa23-bai-039-assignment-pipeline** (Pipeline script from SCM, branch `main`, `Jenkinsfile`, Poll SCM `H/2 * * * *`)
- admin user from `.env`

The agent container reads its connection secret from the controller and connects on its own.

## 4. The pipeline (Task 4)

Stages: **Checkout → Environment Check → Install Dependencies → Test → Generate Report → Archive Artifacts → Send Report**.

- Runs only on `agent { label 'fa23-bai-039-linux' }`.
- `triggers { pollSCM('H/2 * * * *') }`: a push to GitHub starts a build within about 2 minutes.
- **Test** runs `pytest --junitxml` inside `catchError(buildResult: 'FAILURE')`: a failed test marks the build **FAILED**, but the report, archive and send stages still run.
- **Generate Report** writes `reports/test-report.json` with total / passed / failed counts and each test's result and failure message.
- **Archive Artifacts** keeps `reports/**` (junit.xml, pytest-output.txt, build-info.txt, test-report.json) in Jenkins.
- **Send Report** POSTs the JSON to `http://host.docker.internal:5001/report` on every build, passed or failed.

## Required test cases

| Test | Expected |
|------|----------|
| `test_complete_details_and_valid_url_are_saved` | Submission saved successfully |
| `test_missing_registration_number_is_rejected` | Submission rejected |
| `test_invalid_submission_url_is_rejected` | Rejected and not saved |

## Useful commands

```powershell
docker compose ps
docker stats fa23-bai-039-jenkins-controller fa23-bai-039-jenkins-agent
docker logs fa23-bai-039-jenkins-agent
docker exec fa23-bai-039-jenkins-agent ls -la /home/jenkins/agent/workspace/fa23-bai-039-assignment-pipeline
docker compose down          # stop (volumes are kept)
```

See **DEMO_GUIDE.md** for the full Task 5 and Task 6 demonstration.
