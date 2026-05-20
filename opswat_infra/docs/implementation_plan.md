# Internal Enterprise Analytics Platform (IEAP) - Implementation Plan

## Goal Description
Expand the current Infrastructure simulation project into the full Internal Enterprise Analytics Platform (IEAP) to perfectly mirror the complex real-world requirements of the OPSWAT JD. This involves orchestrating 20+ services in a sequential startup chain, implementing a robust daily data pipeline (Fabric -> Parquet -> S3), setting up advanced observability and automated incident response (watchdogs, Telegram alerts, auto-recovery), and deploying via a smart, component-aware GitHub Actions GitOps CI/CD pipeline.

## User Review Required
> [!IMPORTANT]
> **Mock Services Overhead**: Running 20+ distinct containers locally via Docker Compose will be memory intensive on your Ubuntu VM. To simulate the "memory-constrained EC2 instances", I will set strict `mem_limit` constraints on the mock services and configure OOM prevention strategies. Please confirm your VM has at least 8GB of RAM available for this test.

> [!IMPORTANT]
> **Telegram Alerting**: Would you like to provide a real Telegram Bot Token and Chat ID to see actual alert notifications, or should I simply log a mock "Sending Telegram Alert" message to simulate it?

## Open Questions
1. **GitHub Org Secrets**: The JD mentions GitHub org secrets management and PAT rotation. Since we're simulating this in your personal repository, we'll mock the PAT rotation mechanism. Should the script physically rotate a dummy token in AWS SSM to demonstrate the workflow?
2. **Microsoft Fabric MSAL**: Since you may not have actual Microsoft Fabric data, I will build the Python extraction script with the correct MSAL authentication structure and lockfile/resume logic, but mock the actual data fetch. Is this acceptable?

## Proposed Architecture & Stack
- **Compute**: Ubuntu VM (acting as AWS eu-north-1 EC2).
- **Network & Proxy**: Nginx (Path-based routing), OAuth2-Proxy, Cloudflare simulation.
- **Orchestration**: Docker Compose with 20+ mocked services (React frontends, FastAPI backends, PostgreSQL, Redis, worker nodes), employing `depends_on` (condition: service_healthy).
- **Data Pipeline**: Dedicated Python cron job for Fabric -> Parquet -> S3, with lockfiles and state tracking.
- **Secrets & Config**: Ministack (SSM Parameter Store) + Docker `.env` secrets.
- **Observability**: Watchdog bash/python scripts, mock Telegram webhooks, simulated auto-recovery (docker restart, mount unmount/remount).
- **CI/CD**: Advanced `.github/workflows/deploy.yml` using path detection to only build changed services, publish simulated artifacts to S3, and trigger rolling updates with health verification and auto-rollback.

## Proposed Changes

### 1. Expanded Container Orchestration
#### [MODIFY] `docker-compose.yml`
- Expand from 4 services to 20+ services.
- Define `db` (Postgres), `redis`, `frontend-dashboard`, `frontend-admin`, `api-core`, `api-data`, and multiple worker nodes.
- Implement explicit dependency chains (e.g. `api-core` waits for `db` to be healthy).
- Apply memory limits (`deploy.resources.limits.memory`) to simulate constraints and OOM risk.

### 2. Data Pipeline (Fabric -> Parquet -> S3)
#### [NEW] `data-pipeline/extract_fabric.py`
- Python script utilizing MSAL for auth.
- Mock extraction logic that writes to Parquet files using `pandas` and `pyarrow`.
- Uploads resulting files to Ministack S3.
- Implements robust locking (`data.lock`) and resume-from-failure logic (tracking last processed ID in SSM).
#### [NEW] `data-pipeline/cron-setup.sh`
- Installs the daily cron job for the pipeline.

### 3. Observability & Incident Response
#### [NEW] `observability/health_monitor.py`
- 15-minute cron script checking container health endpoints.
#### [NEW] `observability/watchdog.sh`
- Deep checks looking for zombie processes and simulated corrupted docker mounts.
- Implements recovery actions (e.g., `docker compose restart <service>`).
- Fires Telegram webhook alerts on failure.

### 4. Advanced CI/CD
#### [MODIFY] `.github/workflows/deploy.yml`
- Implement path filtering to only build/deploy changed microservices.
- Push built artifacts to Ministack S3 with rotation.
- Add post-deploy health check step.
- Add rollback step if the health check fails.

### 5. Nginx & Security Enhancements
#### [MODIFY] `nginx/nginx.conf`
- Add path-based routing (`/dashboard`, `/api/core`, `/api/data`, etc.).
- Add strict IP allowlisting placeholders (simulating 8 global offices).

## Verification Plan
1. **Startup Chain**: Bring up the 20+ service stack and verify via logs that `api` services waited for `db` health checks before starting.
2. **Data Pipeline**: Manually trigger `extract_fabric.py` and verify Parquet files land in the S3 bucket and lockfiles are handled correctly when simulating a crash.
3. **Recovery Simulation**: Exhaust a container's memory and observe the watchdog triggering a recovery action and a simulated Telegram alert.
4. **CI/CD Rollback**: Intentionally push broken code to a service and observe the GitHub action detect failure and automatically rollback the deployment.
