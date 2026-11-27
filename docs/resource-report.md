# Resource report

One local functional run, 2026-11-27; Docker Engine 29.1.3, Elasticsearch 8.17.4, one node, 512 MiB Java heap, 1 GiB container memory limit. Host reported 28 logical CPUs and approximately 15 GiB RAM. This is not a capacity benchmark.

* Indexed and counted 200 synthetic documents; strict mapping was present.
* A timestamp filter plus timeout filter returned 42 records, as expected from the generator.
* One client-side aggregate request took 79.45 ms; no warm-up or latency distribution was measured.
* One `docker stats` snapshot after the request showed 0.78% CPU and 953.8 MiB / 1 GiB memory. This is not a peak, idle baseline, or sustained load measurement. The memory snapshot was close to the configured limit.

Kibana, larger workloads, recovery, concurrent users and multi-node operation were not tested.
