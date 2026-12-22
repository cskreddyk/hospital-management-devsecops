# Harbor Hospital • DevSecOps training project

Start on your laptop. No AWS account, server or Jenkins installation is needed for the local demo. Use synthetic information only. This is a teaching application with simple add/list workflows. Appointment entries are free text and the system does not check scheduling conflicts, prescribe medication, process payments or deliver clinical care.

## 1 · Start on Windows

1. Extract the ZIP to a writable folder. Install Python 3 with the Windows launcher and Docker Desktop with Linux containers. Start Docker Desktop and wait for the engine to run. The first build needs internet access.
2. Open the extracted folder containing Dockerfile. Click the Explorer address bar, type powershell and press Enter.
3. Run each command below. Stop if one fails. If .env already exists skip the first command. On subsequent launches the included Start.ps1 runs these steps together when script execution is permitted.

~~~powershell
py -3 scripts/init.py
docker build -t hms:local .
docker compose up -d
docker compose ps -a
notepad .env
~~~

On Linux, macOS or WSL with Python 3 and Docker Compose v2, run **bash scripts/start.sh** from this directory. Open .env with a local text editor.

4. The init container should exit with code 0. The other 13 processes should stay running. Wait for the database and queue to become healthy. Visit http://127.0.0.1:8080 and enter the value after STAFF_KEY= in .env. Keep the file private. Each installation generates different values.
5. Open Patients and look for Demo Patient A. Add a fictional appointment, then open Notifications and refresh. An entry with a booking ID should appear. Run **py -3 scripts/smoke.py** or **python3 scripts/smoke.py** for the automated equivalent. This adds a demo booking.
6. Run **docker compose down** to stop. Use **docker compose up -d** to restart. Volumes keep data. The optional **docker compose down -v** permanently removes the local database, cache and queue. Back up before doing this.

## 2 · Understand the design

The React app calls a same-origin FastAPI gateway. The gateway allows just eight known domain names. One image starts separate processes using ROLE. The patient, doctor, appointment, pharmacy, billing, laboratory, record and notification services each filter the shared table by domain. The init process creates and seeds it. Doctor directory reads use Redis. The appointment service sends an opaque ID to RabbitMQ. A worker writes one notification per ID. The system uses a single demo key, without separate staff permissions.

## 3 · Choose the next exercise

- [AWS and Jenkins setup](docs/INSTALLATION.md) starts with an empty AWS sandbox. Read [cost and cleanup](docs/COST-ESTIMATION.md) first.
- [Release guide](docs/DEPLOYMENT.md) covers the Helm, GitOps and progressive delivery paths. [Recovery](docs/ROLLBACK.md) covers rollback and backups.
- [Platform add-ons](docs/OPERATIONS.md) covers monitoring and logs. [Security](security/README.md) defines the boundary for external reviews.
- [Advanced labs](labs/README.md), [common errors](docs/TROUBLESHOOTING.md), [interview practice](docs/INTERVIEW-QUESTIONS.md) and [verification](docs/VALIDATION.md) are independent references.

Do not apply every directory recursively. Several are alternative ways to manage the same resources. No cloud deployment happens when you extract or start the local app.
