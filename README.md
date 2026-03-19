# openclaw-gateway-monitor

Lightweight gateway health monitor with alerting and circuit-breaker fallback.

## Setup
1. Install deps:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
   ```
2. Run every 5 minutes (cron):
   ```bash
   crontab crontab.example
   ```

## Usage
```bash
HEALTH_URL="http://127.0.0.1:7331/health" \
FALLBACK_ROUTES="http://127.0.0.1:7332/health,http://127.0.0.1:7333/health" \
SLACK_WEBHOOK="https://hooks.slack.com/services/xxx/yyy/zzz" \
python3 monitor.py
```

Outputs incident lines to `/Users/redinside/.openclaw/workspace/ops/health-monitor.log` and stores circuit state in `state.json`.
