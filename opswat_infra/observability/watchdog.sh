#!/bin/bash
# Deep checks for Docker mount corruption and zombie processes

echo "[WATCHDOG] Starting deep checks..."

# 1. Check for OOM Killed containers
OOM_CONTAINERS=$(docker ps -a --format '{{.Names}}\t{{.Status}}' | grep 'Exited (137)')
if [ ! -z "$OOM_CONTAINERS" ]; then
    echo "[WATCHDOG] Found OOM Killed containers:"
    echo "$OOM_CONTAINERS"
    echo "[WATCHDOG] [TELEGRAM ALERT SIMULATOR] Containers killed by OOM! Attempting to restart..."
    # Auto-recovery
    for container in $(echo "$OOM_CONTAINERS" | awk '{print $1}'); do
        docker start $container
    done
fi

# 2. Check for mount corruption
# We simulate a mount check by looking for 'input/output error' in docker logs or dmesg
if dmesg | grep -q "Structure needs cleaning"; then
    echo "[WATCHDOG] [TELEGRAM ALERT SIMULATOR] Docker mount corruption detected! Rebooting instance..."
    # sudo reboot
fi

# 3. Zombie processes
ZOMBIES=$(ps aux | awk '{ print $8 }' | grep -c Z)
if [ "$ZOMBIES" -gt 10 ]; then
    echo "[WATCHDOG] [TELEGRAM ALERT SIMULATOR] Too many zombie processes ($ZOMBIES)!"
fi

echo "[WATCHDOG] Checks complete."
