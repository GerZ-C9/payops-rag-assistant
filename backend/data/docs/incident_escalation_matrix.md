# Incident Escalation Matrix

## Who to contact
| Issue type                          | First contact          | Escalation (30 min no response) |
|--------------------------------------|-------------------------|----------------------------------|
| Payment authorization anomaly        | Risk & Auth on-call     | Data Science Manager             |
| Data pipeline failure / late data    | Data Engineering on-call| Platform Lead                    |
| Dashboard / reporting outage         | BI on-call               | Analytics Manager                |
| Suspected fraud pattern              | Fraud Operations         | Fraud Team Lead                  |
| Pricing engine incorrect output      | Pricing Analyst on-call  | Commercial Lead                  |

## SLAs
- Sev-1 incidents must have an initial response within 15 minutes and a
  status update every 30 minutes until resolved.
- Sev-2 incidents must have an initial response within 1 hour.
- Sev-3 incidents are reviewed in the next business day's standup.

## Postmortem requirement
Any Sev-1 incident requires a written postmortem within 3 business days,
covering: timeline, root cause, detection gap (why wasn't it caught
earlier), and at least one concrete monitoring or process improvement.
