# Acceptance gates for future implementation

## Gate 0 — planning (current stage)
- [ ] Inventory of all Compose services, dependencies, ports, volumes and secrets.
- [ ] Written baseline vs optional components, estimated resource requests and cost assumptions.
- [ ] Explicit unknowns, decision log, no committed credentials.
- [ ] No billable or destructive GCP actions.

## Gate 1 — static validation (implementation stage only)
- [ ] `terraform fmt -check -recursive`, `terraform init -backend=false`, `terraform validate` (when Terraform exists).
- [ ] `terraform plan` only with approved project credentials and scope; do not imply init/validate proves deployability.
- [ ] Kubernetes schema validation (e.g. kubeconform), Kustomize/Helm render, policy/security lint.
- [ ] Build images from actual Dockerfiles and run available tests.
- [ ] No secret values in diff; images immutable; pods have requests, limits and probes.

## Gate 2 — cluster smoke checks (only after approval)
- [ ] All expected pods Ready and services discoverable.
- [ ] Migration Job completed successfully, safely rerunnable or explicitly guarded.
- [ ] DB schema available in 8 databases and RabbitMQ connectivity works.
- [ ] Storefront and dashboard work on approved access routes; backend/DB/broker not publicly exposed.
- [ ] Restart a pod: it recovers without manual intervention; persistent data survives pod recreation.
- [ ] Alerts, logs, backup and restore drill verified if enabled.
- [ ] Cost snapshot and safe teardown/rollback documented.

Report each gate as PASS, FAIL, or NOT RUN with evidence; never infer PASS.
