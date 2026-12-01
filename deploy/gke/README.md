# SmartTools demo release on GKE

Run from the seminar workspace using the GCP account authorized for the cluster. The scripts target project `seminar01-515622` and namespace `smarttools`. They keep Docker and Kubernetes credentials in short-lived temporary directories.

```sh
release_dir=$(mktemp -d)
./deploy/gke/build.sh "$release_dir"
./deploy/gke/release.sh "$release_dir/images.json" "$release_dir/manifests"
PYTHONDONTWRITEBYTECODE=1 python3 deploy/gke/smoke.py
```

The build uses the current SmartTools working tree. It pushes distinct immutable release tags and renders workloads by digest. Go builds are cross-compiled for the GKE worker architecture. The registry remains private.

| Workload | Requests per Pod | Dependencies and readiness |
|---|---:|---|
| PostgreSQL | 250m / 512 MiB | 10 GiB RWO, TCP pg_isready, eight databases |
| RabbitMQ | 250m / 512 MiB | 10 GiB RWO, AMQP probe, persistent node name |
| Migration Job | 100m / 96 MiB | Starts after platform Ready and gates backend rollout |
| Eight Go services | 70m / 128 MiB each | Database login scoped per service, readiness checks, broker and upstream services where used |
| Storefront and dashboard | 70m / 128 MiB each | ClusterIP, HTTP or executable readiness, localhost-only port-forward |

The steady workload requests total 1.2 vCPU and 2304 MiB before GKE system Pods. Product media has a separate 10 GiB filesystem PVC. Application and observability traffic stay internal. The demo uses GKE system logging and monitoring. Prometheus, Alertmanager, Jaeger and OTel Collector are deferred. The ingress default-deny and allow rules use GKE Dataplane V2. Egress is unrestricted by Kubernetes NetworkPolicy in this demo.

Fresh demo credentials are created once as Kubernetes Secrets. Avoid printing them. Database workloads use their own database roles. The PostgreSQL superuser is used by bootstrap and migrations. For schema releases, use a new versioned migration Job name, verify migration compatibility and re-apply database grants for newly created objects. To roll back application code, use previous compatible image digests and rerun the smoke checks. Database rollback requires a schema-compatible release or a verified restore. No production data should be imported without a backup and restore rehearsal.

```sh
./deploy/gke/kube.sh port-forward --address=127.0.0.1 service/storefront 13006:3006
./deploy/gke/kube.sh port-forward --address=127.0.0.1 service/dashboard 14000:4000
```

The dashboard requires the seeded administrator. An authorized operator can retrieve the bootstrap password from the namespace secret through a secure local workflow. The application also authenticates admin sessions before exposing management actions.

Pausing the node pool keeps PVCs. For demo backup, export each database with pg_dump and store encrypted copies away from the cluster. Preserve product media separately. RabbitMQ definitions and queue messages have separate backup requirements. Capture a consistent volume backup when messages need preservation and rehearse restoring them before relying on it. Recovery across a zone outage has not been established for zonal PVCs.
