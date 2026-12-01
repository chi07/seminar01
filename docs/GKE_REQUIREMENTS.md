# GKE requirements / design contract

## Objective
Build a reproducible, inexpensive GKE environment for the supplied Compose app, suitable for development/demo/seminar; **not** production or HA. At this phase **definitions only**, no infrastructure code.

## Proposed baseline (pending verification)
- GKE Standard, regional location selected by owner, **zonal cluster** to minimize infrastructure overhead.
- A single node pool at initial rollout; select node machine type after sum of requests, allocatable memory, daemon overhead and actual workload measurement.
- One replica per app workload; no HPA, service mesh, or multi-zone persistence by default.
- Eight backend Go services; storefront + dashboard; PostgreSQL and RabbitMQ; migration Job.
- Only required external HTTP endpoints via one ingress path; internal service-to-service traffic through ClusterIP. Public IP, DNS, TLS and LB costs must be included in estimates.
- Default optional observability tier: OTel collector only if tracing required; Prometheus/Alertmanager/Jaeger enabled as separate opt-in profiles after sizing. Never silently drop observability requirements.
- PostgreSQL option A: in-cluster StatefulSet + PVC (least fixed cost, higher operations/data-loss risk); option B: managed Cloud SQL (better ops, more expensive). Document selected tradeoff.
- RabbitMQ: single-replica StatefulSet + PVC for minimal dev footprint; identify recovery and data-loss risks.
- Product media: a filesystem volume in Compose. Decide PVC vs Cloud Storage and whether multiple replicas are supported; never assume shared RWX semantics.

## Required design outputs when implementation is requested
1. GCP resource inventory and cost assumptions, quota/preflight checklist.
2. Terraform modules for network/GKE/node pool/IAM when authorized.
3. Kubernetes workloads, Services, ConfigMaps, Secret references, PVCs, Job, ingress and policies.
4. Repeatable image build and registry strategy (Artifact Registry; provenance and digest pinning).
5. Explicit database migration and rollback strategy.
6. Validation and teardown instructions without destructive defaults.

## Open variables (fill before apply)
- GCP project ID, billing status, preferred region and zone.
- Monthly budget limit, expected concurrent users, uptime tolerance, dataset size, storage retention.
- DNS names/TLS method and required public/private ingress endpoints.
- Credentials secret backend, Google access model, CI provider.
- Repository Dockerfiles, database Dockerfile and SQL, healthcheck binary presence, OTel/Prometheus config and RabbitMQ plugins.
- Registry image names and whether startup can reconnect after dependencies become ready.

## Forbidden assumptions
Do not assume private GKE nodes plus NAT is cheaper; enumerate NAT, Cloud Load Balancing, persistent disk, logging, and idle cluster charges. Do not assert a free tier applies without validating current billing conditions. Do not use `latest` tags.
