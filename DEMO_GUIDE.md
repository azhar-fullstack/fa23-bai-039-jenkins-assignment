# DEMO GUIDE — Tasks 5 and 6 (FA23-BAI-039)

Follow these steps in order. Each step says what to run, what you should see, and which screenshot to take.
Use **PowerShell** in the project folder:

```powershell
cd E:CodeUniDEVLabAssignment3a23-bai-039-jenkins-assignment
```

Jenkins: http://localhost:8080 (user and password are in the `.env` file)
Job: http://localhost:8080/job/fa23-bai-039-assignment-pipeline/
Repo: https://github.com/azhar-fullstack/fa23-bai-039-jenkins-assignment

---

## Step 0 — Start everything

1. Start **Docker Desktop** and wait until it says "Engine running".
2. Terminal 1 — start the report receiver (keep it open the whole time):

   ```powershell
   C:UsersLenovominiconda3envsmainpython.exe receivereceiver.py
   ```
   You should see `Running on all addresses (0.0.0.0)` and port **5001**.
3. Terminal 2 — start Jenkins:

   ```powershell
   docker compose up -d
   ```
   Wait about 1 minute, then open http://localhost:8080 and log in.

---

## Task 5 — Architecture and workflow

### 5.1 Controller and Agent in separate containers
```powershell
docker ps --format "table {{.Names}}	{{.Image}}	{{.Status}}	{{.Ports}}"
docker network inspect fa23-bai-039-jenkins-network --format "{{range .Containers}}{{.Name}} {{end}}"
docker volume ls --filter name=fa23-bai-039
```
📸 Screenshot: the two containers `fa23-bai-039-jenkins-controller` and `fa23-bai-039-jenkins-agent` (Up), the network and the two volumes.

### 5.2 Controller built-in executors = 0
Open http://localhost:8080/manage/computer/(built-in)/configure → **Number of executors = 0**.
Also http://localhost:8080/manage/computer/ shows the Built-In Node with no executors.
📸 Screenshot both.

### 5.3 Agent connected
Open http://localhost:8080/manage/computer/fa23-bai-039-linux/ → it says **"Agent is connected."**
Open …/configure to show **Name / Labels = fa23-bai-039-linux**, executors = 2, Remote root = /home/jenkins/agent.
📸 Screenshot both. Optional: `docker logs fa23-bai-039-jenkins-agent --tail 20` shows `Connected`.

### 5.4 Pipeline runs on the Agent
Open the job → click **Build Now** (or push a commit) → open the build → **Console Output**.
Look for `Running on fa23-bai-039-linux in /home/jenkins/agent/workspace/fa23-bai-039-assignment-pipeline` and the **Environment Check** lines (Job name, Build number, Agent name).
📸 Screenshot the console and the **Stages** view (all 7 stages).

### 5.5 Agent workspace contains the job files
```powershell
docker exec fa23-bai-039-jenkins-agent ls -la /home/jenkins/agent/workspace/fa23-bai-039-assignment-pipeline
docker exec fa23-bai-039-jenkins-agent ls -la /home/jenkins/agent/workspace/fa23-bai-039-assignment-pipeline/reports
```
📸 Screenshot. (The controller has no such workspace: `docker exec fa23-bai-039-jenkins-controller ls /var/jenkins_home/workspace` is empty or missing.)

### 5.6 Build history and archived artifacts
Open the job page → **Build History** on the left; open a build → **Build Artifacts** (`reports/test-report.json`, `junit.xml`, `pytest-output.txt`, `build-info.txt`) and **Test Result**.
📸 Screenshot.

### 5.7–5.9 Queue demo (stop agent → build waits → start agent → build runs)
```powershell
docker stop fa23-bai-039-jenkins-agent        # controller keeps running
docker ps                                     # only the controller is Up
```
In Jenkins: the agent page shows **offline**. Click **Build Now**.
The build stays in **Build Queue** with the message *"Waiting for next available executor on 'fa23-bai-039-linux'"* (or *"fa23-bai-039-linux is offline"*).
📸 Screenshot the queue (left side of the dashboard) and http://localhost:8080/manage/computer/.

```powershell
docker start fa23-bai-039-jenkins-agent
```
After 10–30 seconds the agent reconnects and the queued build starts and finishes.
📸 Screenshot the build running/finished and the agent "connected" page.

### 5.10 CPU and memory monitoring
Run this while a build is running:
```powershell
docker stats fa23-bai-039-jenkins-controller fa23-bai-039-jenkins-agent
```
The **MEM USAGE / LIMIT** column shows the limits (2 GiB controller, 1 GiB agent). Press Ctrl+C to stop.
CPU limits: `docker inspect fa23-bai-039-jenkins-controller --format '{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'` (2000000000 = 2 CPUs).
📸 Screenshot.

---

## Task 6 — Passing, failing, and corrected builds

Keep the receiver (Terminal 1) running. Jenkins polls GitHub every ~2 minutes, so after each push wait 1–3 minutes for the build to start by itself.

### 6.1 Working code → successful build
The original code is already on GitHub. Make a small harmless change and push, or use the first build:
```powershell
git commit --allow-empty -m "Trigger: original working code"
git push origin main
```
Result: build **SUCCESS**, 3/3 tests passed. The receiver prints `saved ... overall=passed`.
📸 Screenshot the green build and `test-report.json`.

### 6.2–6.4 Deliberate defect → failed build → report received
In `app.py`, inside `validate_submission`, comment out the registration number check:
```python
    # if not reg_no or not reg_no.strip():
    #     errors.append("Registration number is required.")
```
```powershell
git add app.py
git commit -m "Defect: remove registration number validation"
git push origin main
```
Result: build **FAILURE** (red), `test_missing_registration_number_is_rejected` fails, but **Generate Report**, **Archive Artifacts** and **Send Report** still run.
On the PC: `Get-Content test-report.json` shows `"overall_status": "failed"`, `"failed": 1` and the failure message; a copy is in `report-history\test-report-failed-*.json`.
📸 Screenshot the red build, its Test Result, its artifacts, and the received JSON.

### 6.5–6.6 Fix → successful build → updated report
Remove the `#` again so the check is back, then:
```powershell
git add app.py
git commit -m "Fix: restore registration number validation"
git push origin main
```
Result: build **SUCCESS** again, and `test-report.json` now shows `"overall_status": "passed"` with a newer timestamp and build number.
📸 Screenshot the build history (green → red → green) and the updated JSON.

---

## Stopping

```powershell
docker compose down          # stops containers, keeps volumes and build history
```
Do not run `docker compose down -v` unless you want to delete all Jenkins data.
