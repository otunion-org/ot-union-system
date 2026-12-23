# ClamAV daemon scanner adapter

**Status:** provider adapter and mocked protocol tests only. No live ClamAV daemon is provisioned or configured.

## Protocol

The adapter uses clamd's TCP `VERSION` and `INSTREAM` commands. It streams the input in bounded chunks, applies connection/read timeouts, records the daemon version response, and normalizes `OK`, `FOUND`, and `ERROR` outcomes. The existing ingestion gate promotes only an explicit clean result with scanner identity.

## Deployment requirements

- Operate ClamAV as a separately managed, patched service on a private network.
- Never expose clamd TCP port 3310 directly to the public internet.
- Restrict network access to the ingestion worker.
- Configure signature database updates, health checks, resource limits and alerting.
- Verify protocol and version response against the exact deployed ClamAV release.
- Keep uploads disabled until live scanner integration, quarantine crash recovery, tenant ACLs, timeout policy, audit evidence and security review are complete.

This adapter does not install or provision ClamAV. Mocked tests do not prove a live scanner is available or its signatures are current.
