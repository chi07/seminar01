---
name: k8s-security-review
description: Review Kubernetes and GKE configurations for leaked secrets, unnecessary public exposure, permissions, network policies and workload hardening.
---

# Security review

Read `docs/SECURITY_GUARDRAILS.md`.
- Inspect all generated files and git diffs for passwords, tokens, plaintext credential URLs and insecure bootstrap values copied from Compose.
- Check public Services, ingress, admin dashboard access policy, IAM, RBAC, Workload Identity Federation and service accounts.
- Ensure NetworkPolicy enforcement is configured before treating policies as isolation; allow DNS and required inter-service routes.
- Review securityContext without breaking Postgres/RabbitMQ image requirements, plus image digest pinning and resource limits/probes.
- Return prioritized findings with file/line, impact and minimally invasive remediation. Do not claim complete security without runtime verification.
