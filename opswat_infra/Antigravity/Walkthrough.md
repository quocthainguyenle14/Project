# Internal Enterprise Analytics Platform (IEAP) - Walkthrough

The massive Internal Enterprise Analytics Platform (IEAP) project simulation is complete! The codebase now successfully mirrors the complex ownership requirements from the OPSWAT Infrastructure & CloudOps Engineer JD.

## Directory Structure Highlights
All project files are located in `C:\Project\opswat_infra\`.

- `docker-compose.yml`: Auto-generated to contain **20 interconnected services**, including the Ministack (AWS emulator), PostgreSQL database, Redis cache, Nginx reverse proxy, OAuth2-Proxy, and 15 mock microservices (APIs, Frontends, Workers).
- `services/`: Contains the mocked source code and Dockerfiles for the APIs, Workers, and Frontends.
- `data-pipeline/`: Contains the `extract_fabric.py` script simulating the daily MSAL auth, data extraction, Parquet conversion, and S3 upload, along with a cron installer script.
- `observability/`: Contains the Python `health_monitor.py` (15-minute sweep) and the Bash `watchdog.sh` (OOM, mount corruption deep checks + mock Telegram alerting).
- `security/`: Contains `pat_rotation.py` which mocks GitHub PAT rotation via AWS SSM Parameter Store.
- `nginx/`: Nginx proxy configured with IP allowlisting (mock global offices) and path-based routing.
- `.github/workflows/deploy-app.yml`: Advanced GitOps CI/CD using `dorny/paths-filter` to detect component changes, build only affected components, run post-deploy health checks, push deployment artifacts to S3, and trigger auto-rollback on failure.

---

## Testing & Verification Guide

### 1. Launching the 20+ Service Fleet
To see the sequential startup and resource limits in action:
```bash
cd C:\Project\opswat_infra
docker compose up -d
```
> [!NOTE]
> The `depends_on` conditions ensure the APIs wait for PostgreSQL and Redis to be healthy before starting. We applied memory limits (32MB - 128MB per service) to optimize the 10GB total memory constraint.

### 2. Testing the Data Pipeline
Execute the Python data pipeline script:
```bash
cd C:\Project\opswat_infra\data-pipeline
pip install pandas pyarrow boto3
python extract_fabric.py
```
> [!TIP]
> The script creates a lockfile at `/tmp/data_pipeline.lock` and updates the last processed ID in the local AWS SSM Parameter Store (via Ministack). You can run `python extract_fabric.py` multiple times to see the resume state logic function.

### 3. Testing Observability & Telegram Alerts
To run a deep check on zombie processes and OOM killed containers:
```bash
cd C:\Project\opswat_infra\observability
bash watchdog.sh
```
If any containers were recently OOM killed by Docker due to our strict limits, the watchdog will detect them, attempt to auto-restart them, and log a mock Telegram Alert to standard out.

### 4. Running the CI/CD Pipeline
Push this `opswat_infra` repository to your GitHub. 
The `.github/workflows/deploy-app.yml` will automatically trigger. If you edit a file inside `services/api/`, the pipeline will use path detection to **only** rebuild the API services, skipping the workers and frontends. 
It will then execute a health check script and package the entire deployment codebase into a `tar.gz` and push it to the simulated S3 bucket.

## Documentation
As requested, all `md` files (implementation plans, tasks, and this walkthrough) have been synchronized into `C:\Project\opswat_infra\docs\`.
