# Compose inventory — provided snapshot (verify against repository)

## App services (all internal unless stated otherwise)
| Compose name | Listening container port | Dependencies / notes |
|---|---:|---|
| user-service | 3000 | user_db, initial admin credentials |
| product-service | 3000 | product_db, product media filesystem volume, order-service |
| order-service | 3000 | order_db, RabbitMQ, notification-service |
| payment-service | 3000 | payment_db, RabbitMQ, order + inventory service, gateway webhooks |
| inventory-service | 3000 | inventory_db, RabbitMQ |
| promotion-service | 3000 | promotion_db |
| notification-service | 3000 | notification_db, provider keys |
| growth-service | 3000 | growth_db, RabbitMQ, notification-service |
| storefront | 3006 | calls seven backend services, serves public pages |
| dashboard | 4000 | admin service and other service dependencies; protect access |

## Stateful/infra
- PostgreSQL 16 built from `./database`, one server holding 8 named databases: user_db, product_db, order_db, payment_db, inventory_db, promotion_db, notification_db, growth_db.
- database-migrations image from `./database`, executes `/sql/migrate.sh` after database readiness; must run as an idempotent Job and gate apps via release process, **not** simply convert `depends_on`.
- RabbitMQ 3.13 management image, AMQP 5672 + management 15672; enabled_plugins bind mount. No external ports in GKE.
- Product media persistent volume at `/var/lib/product-media`.
- Jaeger all-in-one, OTel Collector (mounted config), Prometheus (mounted config+alerts), Alertmanager (mounted config): propose opt-in dev profile, account for memory.
- Optional operator tools: backup, restore-drill, dlqctl, loadtest. Do not install or schedule automatically.

## Critical Compose-to-GKE conversions
- `build:` requires image build + registry publishing; container images are not built by Kubernetes.
- Compose DNS hostnames become Kubernetes Service DNS names; the short names may still work within a namespace.
- `depends_on` is not a startup mechanism in Kubernetes; use readiness, resilient retries, and a dedicated migration Job.
- Compose `ports` are host publishes, NOT evidence that a backend should be public.
- Health checks `/app/healthcheck` and dashboard `/server --healthcheck` may need `exec` probes; do not assume `/health` endpoints exist. Storefront uses configured `healthcheck_url` pointing to `/`; verify probe implementation.
- Postgres Compose uses local `sslmode=disable` connection URLs; never use external plaintext DB links. Passwords in DSNs must be generated via Secrets and escaped correctly.
- Replace every Compose default/embedded secret: service auth keys, RabbitMQ credentials, DB admin/app credentials, session secrets, webhook secret, initial admin password, external API keys.
- Shared `db_max_conns=10` across eight services: review aggregate connections vs PostgreSQL `max_connections` and memory.
- Verify case-sensitive env variable names in application configuration: Compose uses lowercase keys.

## Internal service map
- `order_service_url`, `notification_service_url`, `inventory_service_url`, `product_service_url`, etc. map to `http://<service-name>:3000` in a common namespace.
- OTLP endpoint Compose default is `http://otel-collector:4318`; if collector omitted, configure telemetry deliberately rather than leaving broken exporter.
