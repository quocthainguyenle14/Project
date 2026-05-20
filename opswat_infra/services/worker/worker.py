import time
import os

worker_id = os.getenv("WORKER_ID", "unknown")

print(f"Worker {worker_id} started. Processing tasks...", flush=True)

while True:
    time.sleep(60)
    print(f"Worker {worker_id} heartbeat", flush=True)
