---
name: terraform-gke
description: Plan and, only on explicit request, implement auditable Terraform for minimal GKE networking, cluster, nodes and IAM.
---

# Terraform for GKE

1. Read project guardrails; distinguish Terraform specification from permitted infrastructure implementation.
2. Design provider version constraints, least-privilege IAM, VPC/subnets, GKE, node pool and documented Terraform backend choice. Prefer the simplest architecture meeting stated requirements.
3. Do not add Cloud NAT, public IPs, dedicated node pools, HA clusters or managed databases without explaining necessity and recurring cost.
4. Structure reusable inputs, environment-specific tfvars examples with no secrets, outputs with no sensitive data and README for init/plan.
5. On implementation request, run `terraform fmt -check -recursive`, `terraform init -backend=false`, `terraform validate`, report actual output. `terraform plan` needs properly scoped credentials; never apply without approval.
6. Include terraform state protections and teardown warning; never silently alter or destroy resources.
