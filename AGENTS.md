# Codex instructions — e-commerce to GKE

## Mission and stage gate
Convert the repository's Docker Compose-based e-commerce platform to a cost-conscious **development/seminar** deployment on Google Kubernetes Engine. **This repository is currently in planning/specification mode.** Do not generate or apply Terraform, Kubernetes, Helm, or deployment workflows until explicitly asked for implementation.

## Source of truth
1. Inspect the actual source repository and Compose file; never assume files, ports, probes, database scripts, or image names exist.
2. Read `docs/GKE_REQUIREMENTS.md`, `docs/COMPOSE_INVENTORY.md`, `docs/SECURITY_GUARDRAILS.md`, and `docs/ACCEPTANCE_CRITERIA.md` before proposing changes.
3. Use project skills from `.agents/skills/` when the task matches; read their complete `SKILL.md` before proceeding.
4. Record unknowns and design decisions in `docs/DECISIONS.md` rather than silently inventing configuration.

## Non-negotiables
- Optimize for the **lowest viable cost**, not high availability. Single zone, one replica per stateless service by default, no autoscaling unless justified.
- Prefer GKE Standard and a single small node pool as a starting hypothesis. **Size only after CPU/memory requests and capacity are estimated.** Never promise a specific machine shape will fit.
- Use Infrastructure as Code (Terraform), declarative Kubernetes manifests (Kustomize or Helm, choose one and justify), and immutable image tags/digests when implementation is authorized.
- Keep PostgreSQL, RabbitMQ, observability, and product media storage choices explicit; state durability and cost tradeoffs. Stateful workloads require persistent volumes and documented backup/recovery; development defaults are not production-ready.
- No credentials in Git, Terraform state outputs, manifest literals, command logs, or example URLs. No default passwords copied from Compose. Inject secrets from a separately managed source.
- Expose only storefront and dashboard when needed; use internal ClusterIP for API, databases, RabbitMQ and observability. Dashboard access must be protected.
- Least privilege, Workload Identity Federation for GKE where appropriate, non-root containers where compatible, requests/limits, readiness/liveness/startup probes, explicit migration ordering, and NetworkPolicy with an enforcing dataplane.
- Never run `terraform apply`, delete resources, enable a billing API, push images, or create billable GCP resources without explicit user authorization.
- Never claim deployment succeeded without command output and evidence.

## Workflow for each task
1. Inventory the repo and identify missing facts.
2. Propose design + cost drivers + operational risks and alternatives.
3. Produce a small implementation plan with files and acceptance checks.
4. Only after explicit implementation request, generate files, run local/static validators where available, and report exact results and blockers.
5. Never change application logic to mask an infrastructure failure.

## Output style
Use Vietnamese in explanations, concise English for file/config symbols. Separate verified observations, assumptions, and decisions. Prefer minimal diff and security-first defaults.
