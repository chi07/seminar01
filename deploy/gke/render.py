"""Render the three Kustomize stages for the demo release."""
import json
from pathlib import Path
import re
import sys

NS = "smarttools"
APPS = ("user", "product", "order", "payment", "inventory", "promotion",
        "notification", "growth", "storefront", "dashboard")
BACKENDS = APPS[:8]


def obj(api, kind, name, **fields):
    metadata = {"name": name}
    if kind != "Namespace":
        metadata["namespace"] = NS
    return {"apiVersion": api, "kind": kind, "metadata": metadata, **fields}


def secret(name, key):
    return {"secretKeyRef": {"name": name, "key": key}}


def env(values):
    return [{"name": key, **({"value": value} if isinstance(value, str)
                            else {"valueFrom": value})} for key, value in values.items()]


def container(name, image, cpu, mem, max_cpu, max_mem, values, port=None, probe=None,
              volume=None, hardened=False, live_probe=None):
    entry = dict(name=name, image=image, env=env(values), resources={
        "requests": {"cpu": cpu, "memory": mem},
        "limits": {"cpu": max_cpu, "memory": max_mem},
    })
    if port:
        entry["ports"] = [{"containerPort": port}]
    if probe:
        entry["readinessProbe"] = dict(probe, periodSeconds=5, timeoutSeconds=3)
        entry["startupProbe"] = dict(probe, periodSeconds=5, timeoutSeconds=3, failureThreshold=60)
        if live_probe:
            entry["livenessProbe"] = dict(live_probe, periodSeconds=15, timeoutSeconds=3)
    if volume:
        entry["volumeMounts"] = [{"name": "data", "mountPath": volume[1]}]
    if hardened:
        entry["securityContext"] = {"runAsNonRoot": True, "runAsUser": 65532,
                                    "allowPrivilegeEscalation": False,
                                    "capabilities": {"drop": ["ALL"]}}
    return entry


def pod(name, entry, volume=None, restart="Always", fs_group=None):
    spec = {"automountServiceAccountToken": False, "restartPolicy": restart,
            "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
            "containers": [entry]}
    if fs_group:
        spec["securityContext"]["fsGroup"] = fs_group
    if volume:
        spec["volumes"] = [{"name": "data", "persistentVolumeClaim": {"claimName": volume[0]}}]
    return {"metadata": {"labels": {"app": name}}, "spec": spec}


def service(name, port):
    return obj("v1", "Service", name, spec={"type": "ClusterIP",
               "selector": {"app": name}, "ports": [{"port": port, "targetPort": port}]})


def pvc(name, size):
    return obj("v1", "PersistentVolumeClaim", name, spec={"accessModes": ["ReadWriteOnce"],
               "storageClassName": "standard-rwo", "resources": {"requests": {"storage": size}}})


def workload(name, entry, volume=None, stateful=False, fs_group=None):
    spec = {"replicas": 1, "selector": {"matchLabels": {"app": name}},
            "template": pod(name, entry, volume, fs_group=fs_group)}
    if stateful:
        spec["serviceName"] = name
    else:
        spec["strategy"] = {"type": "Recreate"}
    return obj("apps/v1", "StatefulSet" if stateful else "Deployment", name, spec=spec)


def peer(names):
    return {"podSelector": {"matchExpressions": [{"key": "app", "operator": "In", "values": names}]}}


def policy(name, targets, sources, ports):
    return obj("networking.k8s.io/v1", "NetworkPolicy", name, spec={
        "podSelector": peer(targets)["podSelector"], "policyTypes": ["Ingress"],
        "ingress": [{"from": [peer(sources)], "ports": [
            {"port": port, "protocol": "TCP"} for port in ports]}]})


def write_stage(root, name, resources):
    folder = root / name
    folder.mkdir(parents=True, exist_ok=True)
    files = []
    for index, resource in enumerate(resources):
        file = f"{index:02d}-{resource['metadata']['name']}.json"
        (folder / file).write_text(json.dumps(resource, indent=2) + "\n")
        files.append(file)
    (folder / "kustomization.yaml").write_text(json.dumps({
        "apiVersion": "kustomize.config.k8s.io/v1beta1", "kind": "Kustomization",
        "resources": files,
    }))


def main():
    images = json.loads(Path(sys.argv[1]).read_text())
    rabbit = sys.argv[2]
    root = Path(sys.argv[3])
    for image in [*(images[name] for name in (*APPS, "postgres")), rabbit]:
        if not re.search(r"@sha256:[0-9a-f]{64}$", image):
            raise ValueError("Every release image must be pinned by digest")

    backend_names = [f"{name}-service" for name in BACKENDS]
    postgres_env = {"POSTGRES_USER": "ecommerce", "POSTGRES_DB": "user_db",
                    "POSTGRES_PASSWORD": secret("platform", "postgres-password")}
    db_probe = {"exec": {"command": ["pg_isready", "-h", "127.0.0.1", "-U", "ecommerce", "-d", "user_db"]}}
    mq_probe = {"tcpSocket": {"port": 5672}}
    db_volume = ("postgres-data", "/var/lib/postgresql/data")
    mq_volume = ("rabbitmq-data", "/var/lib/rabbitmq")
    media_volume = ("product-media", "/var/lib/product-media")
    db = container("postgres", images["postgres"], "250m", "512Mi", "1", "1Gi",
                   dict(postgres_env, PGDATA="/var/lib/postgresql/data/pgdata"), 5432,
                   db_probe, db_volume, live_probe=db_probe)
    mq = container("rabbitmq", rabbit, "250m", "512Mi", "1", "1Gi",
                   {"RABBITMQ_DEFAULT_USER": "smarttools",
                    "RABBITMQ_DEFAULT_PASS": secret("platform", "rabbit-password"),
                    "RABBITMQ_NODENAME": "rabbit@rabbitmq-0"}, 5672, mq_probe, mq_volume, live_probe=mq_probe)
    write_stage(root, "namespace", [obj("v1", "Namespace", NS)])
    write_stage(root, "platform", [
        obj("networking.k8s.io/v1", "NetworkPolicy", "default-deny-ingress",
            spec={"podSelector": {}, "policyTypes": ["Ingress"]}),
        policy("postgres-clients", ["postgres"], backend_names + ["database-migrations"], [5432]),
        policy("rabbitmq-clients", ["rabbitmq"], backend_names, [5672]),
        policy("backend-clients", backend_names, [*backend_names, "storefront", "dashboard"], [3000]),
        pvc("postgres-data", "10Gi"), pvc("rabbitmq-data", "10Gi"), pvc("product-media", "10Gi"),
        service("postgres", 5432), service("rabbitmq", 5672),
        workload("postgres", db, db_volume, stateful=True),
        workload("rabbitmq", mq, mq_volume, stateful=True),
    ])
    migration = container("migrate", images["postgres"], "100m", "96Mi", "500m", "256Mi",
                          dict(postgres_env, PGHOST="postgres"))
    migration["command"] = ["/sql/migrate.sh"]
    write_stage(root, "migration", [obj("batch/v1", "Job", "database-migrations", spec={
        "backoffLimit": 2, "activeDeadlineSeconds": 480,
        "template": pod("database-migrations", migration, restart="Never"),
    })])

    apps = []
    for app in APPS:
        backend = app in BACKENDS
        name = f"{app}-service" if backend else app
        port = 3000 if backend else (3006 if app == "storefront" else 4000)
        common = {
            "SERVICE_AUTH_SECRET": secret("app-auth", "service-auth"),
            "DASHBOARD_SERVICE_AUTH_SECRET": secret("app-auth", "dashboard-auth"),
            "LOG_LEVEL": "info",
        }
        if backend:
            common.update({"SERVICE_NAME": name, "DB_MAX_CONNS": "5", "DB_MIN_CONNS": "1",
                           f"{app.upper()}_PORT": str(port),
                           f"{app.upper()}_DATABASE_URL": secret(f"{app}-database", "url")})
        upstream = {
            "product": ["order"], "order": ["notification"],
            "payment": ["order", "inventory"], "growth": ["notification"],
            "storefront": ["user", "product", "order", "payment", "inventory", "promotion", "growth"],
            "dashboard": ["user"],
        }
        common.update({f"{key.upper()}_SERVICE_URL": f"http://{key}-service:3000"
                       for key in upstream.get(app, [])})
        if app in {"order", "inventory", "payment", "growth", "notification"}:
            common["BROKER_URL"] = secret("platform", "broker-url")
        if app == "user":
            common.update(ADMIN_EMAIL="admin@smarttools.local",
                          ADMIN_PASSWORD=secret("admin-bootstrap", "password"))
        if app == "product":
            common.update(PRODUCT_MEDIA_DRIVER="filesystem", PRODUCT_MEDIA_LOCAL_ROOT="/var/lib/product-media")
        if app == "payment":
            common["PAYMENT_WEBHOOK_SECRET"] = secret("app-auth", "payment-webhook")
        if app == "storefront":
            common.update(STOREFRONT_PORT="3006", HEALTHCHECK_URL="http://127.0.0.1:3006/",
                          SESSION_SECRET=secret("app-auth", "storefront-session"))
        if app == "dashboard":
            common.update(DASHBOARD_PORT="4000", DASHBOARD_SESSION_SECRET=secret("app-auth", "dashboard-session"))
        probe = {"exec": {"command": ["/server", "--healthcheck"] if app == "dashboard" else ["/app/healthcheck"]}}
        live = {"httpGet": {"path": "/livez", "port": port}} if backend else probe
        volume = media_volume if app == "product" else None
        entry = container(name, images[app], "70m", "128Mi", "500m", "384Mi",
                          common, port, probe, volume, hardened=True, live_probe=live)
        apps += [service(name, port), workload(name, entry, volume, fs_group=65532 if volume else None)]
    write_stage(root, "apps", apps)


if __name__ == "__main__":
    main()
