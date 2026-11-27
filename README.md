# Elasticsearch network observability lab

A local single-node lab for generating synthetic structured network logs, applying a strict index mapping, and querying error counts and packet-loss aggregates. Synthetic values are not observations of a real system.

```mermaid
flowchart LR
  G[Synthetic log generator] -->|bulk JSON| E[(Elasticsearch)]
  Q[Query DSL] --> E
  E --> A[Status and packet-loss aggregates]
  K[Optional Kibana] --> E
```

## Run

Prerequisites: Docker Compose and Python 3.10+. Start only Elasticsearch with `docker compose up -d elasticsearch`; optionally start Kibana using `docker compose --profile ui up -d`. Wait until `curl http://localhost:19200` succeeds. Run `python src/lab.py --count 200`. The command creates the index if absent, uses stable synthetic IDs to make reruns replace the same documents, performs a timestamp range query, groups by status and node, and reports average synthetic loss, connection errors and timeouts. It prints measured client-side search elapsed time. Inspect `config/index.json` and `src/lab.py` for the mapping and Query DSL.

Services are bound to loopback with security disabled for local testing. Never expose this setup to a network. This is one node without replicas and is not a production deployment. Elasticsearch may require a suitable `vm.max_map_count`; follow the official documentation for your own local host instead of changing another system.

After generating exactly 200 records, run `python tests/live_check.py` to check the live strict mapping and the timestamp-filtered timeout count. Run `python -m unittest discover -s tests -v` for isolated unit tests. Unit tests do not verify the service. For actual measurements, record input count, versions, elapsed client time, idle/load `docker stats --no-stream`, and host resources in a local ignored file. See [resource report](docs/resource-report.md) and [troubleshooting](docs/troubleshooting.md). A recorded local integration check is documented in the resource report.

Stop with `docker compose --profile ui down`. `docker compose --profile ui down -v` also deletes this lab's index data irreversibly. [Elastic local Docker guidance](https://www.elastic.co/search-labs/tutorials/install-elasticsearch/docker).
