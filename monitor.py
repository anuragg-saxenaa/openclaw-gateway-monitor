#!/usr/bin/env python3
import json
import os
import time
from pathlib import Path
from typing import Dict, Optional

import requests

HEALTH_URL = os.getenv("HEALTH_URL", "http://127.0.0.1:7331/health")
FALLBACKS = [u.strip() for u in os.getenv("FALLBACK_ROUTES", "http://127.0.0.1:7332/health").split(",") if u.strip()]
SLACK_WEBHOOK = os.getenv("SLACK_WEBHOOK", "")
STATE_PATH = Path(os.getenv("STATE_PATH", "state.json"))
LOG_PATH = Path(os.getenv("LOG_PATH", "/Users/redinside/.openclaw/workspace/ops/health-monitor.log"))
FAIL_THRESHOLD = int(os.getenv("FAIL_THRESHOLD", "2"))
TIMEOUT = float(os.getenv("TIMEOUT", "5"))


def load_state() -> Dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"failures": 0, "breaker_open": False, "active_route": HEALTH_URL}


def save_state(state: Dict) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2))


def classify_root_cause(msg: str) -> str:
    m = msg.lower()
    if "timed out" in m:
        return "network_timeout"
    if "connection" in m or "refused" in m:
        return "service_unreachable"
    if "401" in m or "403" in m:
        return "auth_failure"
    if "5" in m[:3] or "server" in m:
        return "gateway_internal_error"
    return "unknown"


def alert(text: str) -> None:
    print(text)
    if SLACK_WEBHOOK:
        requests.post(SLACK_WEBHOOK, json={"text": text}, timeout=TIMEOUT)


def check(url: str) -> Optional[str]:
    try:
        r = requests.get(url, timeout=TIMEOUT)
        if r.ok:
            return None
        return f"HTTP {r.status_code}"
    except Exception as e:
        return str(e)


def log_event(status: str, route: str, detail: str) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} | {status} | {route} | {detail}\n"
    with LOG_PATH.open("a") as f:
        f.write(line)


def run_once() -> int:
    state = load_state()
    err = check(HEALTH_URL)
    if not err:
        state.update({"failures": 0, "breaker_open": False, "active_route": HEALTH_URL})
        log_event("OK", HEALTH_URL, "healthy")
        save_state(state)
        return 0

    state["failures"] = state.get("failures", 0) + 1
    root = classify_root_cause(err)
    log_event("FAIL", HEALTH_URL, f"{root}: {err}")

    if state["failures"] >= FAIL_THRESHOLD:
        state["breaker_open"] = True
        for route in FALLBACKS:
            ferr = check(route)
            if not ferr:
                state["active_route"] = route
                alert(f"🚨 Gateway down. Circuit open. Fallback active: {route} (cause={root})")
                save_state(state)
                return 1
        alert(f"🛑 Gateway down. No fallback healthy. cause={root} detail={err}")

    save_state(state)
    return 1


if __name__ == "__main__":
    raise SystemExit(run_once())
