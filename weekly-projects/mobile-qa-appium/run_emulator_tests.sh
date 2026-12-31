#!/usr/bin/env bash
set -euo pipefail
mkdir -p artifacts
adb devices -l > artifacts/adb-devices.txt
export MOBILE_UDID
MOBILE_UDID="$(adb devices | awk '$2=="device" {print $1}' | head -n 1)"
test -n "$MOBILE_UDID"
appium --address 127.0.0.1 --port 4723 --log artifacts/appium.log > artifacts/appium-console.log 2>&1 &
appium_pid=$!
trap 'kill "$appium_pid" 2>/dev/null || true' EXIT
for attempt in $(seq 1 60); do
  if curl --fail --silent http://127.0.0.1:4723/status >/dev/null; then break; fi
  sleep 1
done
curl --fail --silent http://127.0.0.1:4723/status
python -m pytest --mobile -m mobile -v --junitxml=artifacts/mobile-junit.xml
