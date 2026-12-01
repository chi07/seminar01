# Security guardrails

- No hard-coded passwords, sample production secrets, token dumps, secrets in TF vars committed to Git, or cleartext Kubernetes Secret YAML with real values.
- Secret setup must document source and rotation. Prefer Secret Manager + CSI/External Secrets only when lifecycle, cost, and identity needs justify it; simple development secret bootstrapping is permissible if kept outside Git and logs.
- Limit GCP IAM to required identities and scoped permissions; prohibit service account JSON key files when Workload Identity Federation can be used.
- Restrict public ingress to storefront; dashboard only after access policy established. APIs, admin UIs, RabbitMQ management, Postgres, Jaeger, Prometheus, Alertmanager remain private by default.
- Use Kubernetes NetworkPolicy **only with actual enforcement enabled**; document permitted app-to-app, DB, broker, DNS, and telemetry flows before switching on default-deny.
- Configure securityContext and Pod Security Admission appropriately; verify PostgreSQL/RabbitMQ/container filesystem requirements before enabling read-only rootfs and arbitrary UID.
- Requests + limits for each container, probe timeouts/startup allowance, bounded retries, image scanning, digest-pin deployed images.
- Separate infrastructure and app deployment identities; explicit approval for destructive actions or resource creation.
- Treat in-cluster Postgres/RabbitMQ as non-HA. Define backup destination, retention, restore drill and acceptable data loss before moving any real data.
- No secrets or PII in logging, outputs, errors, Terraform state or screenshots.
