#!/bin/bash
# Simulates installing the daily cron job on EC2 #3

CRON_JOB="0 2 * * * cd /opt/ieap/data-pipeline && python3 extract_fabric.py >> /var/log/ieap/fabric_pipeline.log 2>&1"

# Add to current crontab
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
echo "Cron job installed successfully for Fabric data pipeline."
