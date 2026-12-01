---
name: gke-platform-design
description: Design a low-cost GKE Standard environment for the Compose e-commerce platform, including sizing, tradeoffs, and cost drivers before implementation.
---

# GKE platform design

Read `AGENTS.md` and `docs/GKE_REQUIREMENTS.md` first.
1. Identify actual GCP region, budget, expected load and service resource baselines; mark unknowns, do not invent them.
2. Compare zonal Standard single-node-pool minimum with alternatives as appropriate, including cluster management, GCE instances, disks, load balancer, NAT, logging, Artifact Registry, backups and Cloud SQL costs.
3. Calculate requests + Kubernetes/system reserve and allocatable capacity; identify risk of one node hosting 10 application pods plus two stateful pods.
4. Present topology, cost assumptions, SPOFs, and scale-up triggers. Don't commit Terraform or create cloud resources during specification phase.
5. Log decisions in `docs/DECISIONS.md`; report evidence, uncertainty and open decisions.
