# Health Check API

The monitor expects an HTTP endpoint:

- **URL**: `GET /health`
- **Success**: `200 OK`
- **Failure**: non-2xx or timeout/connection error

Example healthy response:

```json
{"status":"ok","gateway":"up"}
```

Any non-2xx is treated as unhealthy and contributes to circuit-breaker failure count.
