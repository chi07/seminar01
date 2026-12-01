# Codex GKE planning pack

This folder is a **specification-only** instruction package to copy into the root of an existing repository. It intentionally contains **no Terraform, Kubernetes YAML, or deploy scripts**.

1. Copy `AGENTS.md`, `.agents/skills/`, and `docs/` to the repository root; merge carefully if there is already an `AGENTS.md`.
2. Ensure the original Compose file and source code are in that repository. The supplied Compose snapshot was used to draft `docs/COMPOSE_INVENTORY.md`, but source files and scripts have NOT been inspected.
3. Start Codex from the repository root and ask it to **audit and propose GKE implementation plan only**, without modifying infrastructure or executing cloud actions.
4. Review open items in `docs/GKE_REQUIREMENTS.md` and `docs/DECISIONS.md` before allowing implementation.

Suggested prompt:
> Read AGENTS.md and all docs/*.md, inspect the actual Compose file, Dockerfiles, code and ops configs, then deliver a minimal-cost GKE Standard design, an explicit service mapping, resource sizing assumptions, monthly cost drivers, threat model, and file-by-file implementation plan. Do not create Terraform/Kubernetes manifests or access GCP yet. Mark missing data and decisions clearly.

`AGENTS.md` is the repository-wide durable instruction file. Each reusable skill uses the supported `.agents/skills/<skill>/SKILL.md` structure. There is no special global `skills.md` required by Codex.
