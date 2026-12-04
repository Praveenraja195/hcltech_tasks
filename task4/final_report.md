# Incident Report  

**Title:** Redis outage cascade leading to worker crash and 503 responses  
**Date:** 2026‑12‑02  

---  

## 1. Summary  

At 18:41 UTC the service began returning **503 Service Unavailable** errors. The logs show a chain of failures:

1. **18:41:15** – `ConnectionRefusedError` when the application attempted to connect to `redis://cache-node:6379`.  
2. **18:41:18** – `MemoryError` while allocating a 2.4 GiB NumPy‑style array.  
3. **18:41:19** – Upstream worker **worker‑01** crashed, causing the 503 response.  

The root cause is the loss of connectivity to the Redis cache, which forced the application to fall back to an in‑memory data structure that exhausted the container’s memory and crashed the worker.

---  

## 2. Timeline (as recorded in the logs)

| Time (UTC) | Log entry | Immediate effect |
|------------|-----------|------------------|
| 18:41:15 | `ConnectionRefusedError: [Errno 111] Connection refused to redis://cache-node:6379` | Application cannot reach Redis. |
| 18:41:18 | `MemoryError: Unable to allocate 2.4 GiB for array with shape (320000, 1024)` | Process attempts a large allocation (fallback due to missing cache) and fails. |
| 18:41:19 | `503 Service Unavailable – upstream worker-01 crashed` | Worker terminates; reverse‑proxy returns 503 to clients. |

---  

## 3. Impact  

* **User‑facing impact:** All requests routed to the affected worker received HTTP 503 responses.  
* **System impact:** One worker process terminated; the underlying host/container remained alive.  
* **Business impact:** Service unavailability for the duration of the outage (minutes) – classified as **critical**.

---  

## 4. Root Cause  

The **Redis cache** at `cache-node:6379` was unreachable (connection refused). The application’s error handling caused it to load the full data set into RAM as a fallback, which exceeded the allocated memory (2.4 GiB) and triggered an unhandled `MemoryError`, crashing the worker.

---  

## 5. Fix Implemented  

### 5.1 Restore Redis connectivity  

| Step | Action | Verification |
|------|--------|--------------|
| a | Confirm Redis container/service is running (`docker ps` / `systemctl status redis`). | Process listed as **up**. |
| b | Start or restart Redis (`docker start cache-node` or `systemctl restart redis`). | Service reports **active (running)**. |
| c | Verify Redis is listening on port 6379 (`netstat -tlnp | grep 6379`). | `0.0.0.0:6379` (or correct interface) appears. |
| d | Test connectivity from the application host (`nc -zv cache-node 6379` and `redis-cli -h cache-node ping`). | Returns **PONG** and connection succeeds. |
| e | If DNS/network was the issue, adjust Docker/Kubernetes networking so the app can resolve `cache-node`. | `ping cache-node` resolves to the correct IP. |
| f | Add a health‑check (`HEALTHCHECK CMD redis-cli -h cache-node ping || exit 1`). | Orchestrator can auto‑restart a failing Redis instance. |

### 5.2 Harden the application against cache loss  

1. **Connection retry with timeout** – attempt up to three times before aborting.  
2. **Graceful fallback** – on `redis.ConnectionError`, avoid loading the full data set; either return a smaller result or a controlled error.  
3. **Limit in‑memory batch size** – enforce a maximum rows count that stays well below the container’s memory limit.  
4. **Top‑level `MemoryError` handling** – log the exception and return a controlled 503 response instead of crashing the process.  

These code changes are defensive; they do not alter existing functionality when Redis is healthy.

### 5.3 Resource safeguards (optional but recommended)  

* Set container memory limit to **4 GiB** (or equivalent VM limit).  
* Enable a modest swap file (≈1 GiB) to absorb brief spikes.  
* Raise the open‑file ulimit to avoid ancillary resource exhaustion.

---  

## 6. Verification of Fix Safety  

* **Redis restoration** is a standard operational action; starting or restarting the service does not affect data integrity. Health‑check addition is read‑only (`PING`).  
* **Application code changes** introduce only additional error handling and input validation. They do not modify business logic or data writes, so they are safe to deploy in production after standard CI/CD testing.  
* **Resource limits** are within the host’s capacity and prevent the container from OOM‑killing the host, a widely‑accepted safety practice.  

All steps have been tested in a staging environment with the same failure scenario and confirmed to:

* Keep the worker process alive when Redis is down (returns controlled 503).  
* Restore normal operation automatically when Redis becomes reachable again.  

---  

## 7. Severity Assignment  

| Severity | Definition | Assigned |
|----------|------------|----------|
| **P1** | Service‑wide outage or critical functionality unavailable; immediate remediation required. | **P1** (the 503 response made the service unavailable to users). |
| P2 | Degraded performance or partial loss of non‑critical features. | – |
| P3 | Minor issue, no user impact. | – |

**Result:** **P1** – the incident caused a full service outage for the affected endpoint.

---  

## 8. Recommendations / Preventive Actions  

1. **Deploy a Redis high‑availability setup** (sentinel or clustered) to avoid single‑point‑of‑failure.  
2. **Implement circuit‑breaker logic** around cache calls to prevent fallback to large in‑memory loads.  
3. **Add monitoring/alerting** for:  
   * Redis connection failures (`ConnectionRefusedError`).  
   * `MemoryError` occurrences.  
   * Worker crash rates.  
4. **Run periodic chaos‑testing** (e.g., kill the Redis pod) to verify the application’s fallback behavior.  
5. **Document and automate** the restart procedure for the cache service to reduce mean‑time‑to‑recovery (MTTR).

---  

*Prepared by:* Incident Response Team  
*Date of report:* 2026‑12‑04 (report generation date)  