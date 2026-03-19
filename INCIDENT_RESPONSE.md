# Incident Response Playbook

1. **Detect**: Monitor logs a FAIL event and increments failure counter.
2. **Contain**: After threshold, circuit breaker opens and tries fallback routes.
3. **Notify**: Slack alert is sent with root-cause class.
4. **Investigate**:
   - Check `health-monitor.log`
   - Verify gateway process (`openclaw gateway status`)
   - Inspect network/auth errors from alert detail
5. **Recover**:
   - Restart gateway (`openclaw gateway restart`)
   - Confirm `/health` returns 200
   - Ensure monitor logs `OK` and breaker closes
6. **Postmortem**: Capture timeline, cause class, and preventative action.
