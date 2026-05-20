import requests
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# List of internal endpoints to monitor
SERVICES = {
    "api-1": "http://api-1:8000/health",
    "api-2": "http://api-2:8000/health",
    "api-3": "http://api-3:8000/health",
    "api-4": "http://api-4:8000/health",
    "api-5": "http://api-5:8000/health",
    "ministack": "http://ministack:4566/_localstack/health"
}

def send_telegram_alert(service, error_msg):
    logger.error(f"[TELEGRAM ALERT SIMULATOR] Service {service} is DOWN! Error: {error_msg}")
    # We are simulating the telegram webhook call per user request
    # requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": f"Alert! {service} is down!"})

def check_health():
    for name, url in SERVICES.items():
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                logger.info(f"{name} is healthy.")
            else:
                send_telegram_alert(name, f"HTTP {resp.status_code}")
        except Exception as e:
            send_telegram_alert(name, str(e))

if __name__ == "__main__":
    logger.info("Starting 15-minute Health Monitor Sweep")
    check_health()
    logger.info("Health Monitor Sweep Complete")
