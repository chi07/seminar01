---
name: compose-to-k8s
description: Map Docker Compose services, environment, dependencies, ports, volumes and health checks into a safe Kubernetes deployment design without exposing internal components.
---

# Compose to Kubernetes

1. Read the actual `docker-compose.yml` or `compose.yaml`; verify everything against `docs/COMPOSE_INVENTORY.md` and update discrepancies.
2. Produce a table per service: image build context, container port, Service type, env ConfigMap/Secret, dependencies, CPU/memory, probes, PVC, public exposure.
3. Replace `depends_on` with readiness checks, startup retries and an idempotent migration Job. Verify `healthcheck` commands work in built images.
4. Preserve 8 independent database names; never accidentally consolidate schemas. Handle media persistence explicitly.
5. Prefer ClusterIP for all internal workloads. Storefront/dashboard are the only candidate ingress routes and dashboard requires an access decision.
6. Generate manifests only when explicitly authorized; validate schema, references, DNS and secret names before calling work complete.
