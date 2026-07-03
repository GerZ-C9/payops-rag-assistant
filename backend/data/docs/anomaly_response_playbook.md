# Anomaly Response Playbook — Immediate Payments Platform

## Severity levels
- **Sev-1 (Critical):** Anomaly z-score > 6, or affects more than 3 acquirers
  simultaneously. Page the on-call engineer immediately. Target response: 15 min.
- **Sev-2 (High):** Anomaly z-score between 4 and 6, isolated to a single
  issuer or acquirer. Notify the operations channel. Target response: 1 hour.
- **Sev-3 (Medium):** Anomaly z-score between 3 and 4. Log for the daily
  review. No immediate page required.

## Standard triage steps
1. Confirm the anomaly is not caused by a scheduled batch job or a known
   maintenance window (check the change calendar first).
2. Cross-check the affected merchant/issuer/acquirer against the fraud
   watchlist.
3. If the anomaly correlates with a spike in declined transactions, escalate
   to the Risk team directly — this pattern usually indicates an
   authorization outage upstream, not fraud.
4. If the anomaly is a volume drop (negative z-score) lasting more than
   20 minutes, treat it as a potential system downtime event and notify the
   infrastructure team.
5. Document the root cause and resolution in the incident log within 24
   hours of closing the alert.

## Common false positives
- End-of-month billing cycles for recurring merchants (e.g. utilities,
  subscriptions) regularly produce volume spikes that are not anomalous.
- Regional holidays affect specific countries only — always check the
  holiday calendar before escalating a country-level drop.
- New merchant onboarding causes an expected ramp-up period of roughly 2
  weeks where z-scores will be unstable due to a thin historical baseline.
