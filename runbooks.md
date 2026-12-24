## gateway | Gateway errors
After a deployment, compare HTTP 502 rates by release and inspect upstream health checks.
For HTTP 504 timeouts, compare gateway latency with the upstream request duration.

## quota | API rate limits
For HTTP 429 responses, wait for the Retry-After interval before retrying.
When the header is absent, use exponential backoff with jitter and stop after three attempts.

## queue | Worker backlog
If queue depth rises, compare incoming jobs per minute with worker throughput.
If throughput is flat and workers are healthy, check the oldest pending job age before scaling.

## pool | Database pool exhaustion
When database connection requests time out, inspect pool utilization and long-running transactions.
If idle connections never return to the pool, trace connection cleanup in the latest release.

## replica | Stale dashboard
For stale dashboard values, compare the read replica replay timestamp with the primary.
If replication lag exceeds 60 seconds, display the dashboard freshness warning.

## deploy | Release rollback
Before a rollback, confirm the previous release supports the current database schema.
After a rollback, verify the error rate and latency against the baseline for ten minutes.
