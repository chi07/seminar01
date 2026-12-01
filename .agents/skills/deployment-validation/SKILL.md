---
name: deployment-validation
description: Validate Terraform and Kubernetes configuration, image builds, migrations and GKE rollout with pass/fail evidence and no unauthorized deployment.
---

# Deployment validation

Read `docs/ACCEPTANCE_CRITERIA.md`.
1. Identify current phase and allowable commands. Never `apply`, deploy or delete without explicit user authorization.
2. Check static Terraform/Kubernetes lint and image build only if implementation files exist and tools are available.
3. Verify migration Job ordering and safety, probes, internal service routing, PVC claims, ingress endpoints and secret references.
4. In approved cluster tests, check pods Ready, 8 databases, RabbitMQ connectivity, persistence across pod recreation and external access controls.
5. Publish concise PASS/FAIL/NOT RUN report, commands/output, blockers and rollback advice. Do not paper over failing checks by deleting security settings.
