"""Create credentials once and provision one database login per service."""
import base64
import json
from pathlib import Path
import secrets
import subprocess
import sys

KUBE = str(Path(__file__).resolve().with_name("kube.sh"))
DATABASES = ("user", "product", "order", "payment", "inventory", "promotion", "notification", "growth")


def kubectl(*args, **kwargs):
    return subprocess.run([KUBE, *args], text=True, check=True, **kwargs)


def get_or_create(name, values):
    result = kubectl("get", "secret", name, "--ignore-not-found", "-o", "json", capture_output=True)
    if result.stdout.strip():
        return {key: base64.b64decode(value).decode() for key, value in
                json.loads(result.stdout)["data"].items()}
    data = {"apiVersion": "v1", "kind": "Secret",
            "metadata": {"name": name, "namespace": "smarttools"}, "stringData": values}
    kubectl("create", "-f", "-", input=json.dumps(data))
    return values


def initialize_secrets():
    rabbit = secrets.token_hex(24)
    get_or_create("platform", {"postgres-password": secrets.token_hex(24), "rabbit-password": rabbit,
                              "broker-url": f"amqp://smarttools:{rabbit}@rabbitmq:5672/"})
    get_or_create("app-auth", {key: secrets.token_hex(32) for key in
                               ("service-auth", "dashboard-auth", "storefront-session",
                                "dashboard-session", "payment-webhook")})
    get_or_create("admin-bootstrap", {"password": secrets.token_hex(24)})


def create_database_accounts():
    for service in DATABASES:
        role = f"{service}_app"
        database = f"{service}_db"
        password = secrets.token_hex(24)
        url = f"postgresql://{role}:{password}@postgres:5432/{database}?sslmode=disable"
        values = get_or_create(f"{service}-database", {"url": url})
        password = values["url"].split(":", 2)[2].split("@", 1)[0]
        if len(password) != 48 or any(char not in "0123456789abcdef" for char in password):
            raise ValueError("Invalid generated database password")
        sql = f"""
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{role}') THEN
    CREATE ROLE "{role}" LOGIN PASSWORD '{password}';
  END IF;
END $$;
REVOKE CONNECT ON DATABASE "{database}" FROM PUBLIC;
GRANT CONNECT ON DATABASE "{database}" TO "{role}";
GRANT USAGE ON SCHEMA public TO "{role}";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "{role}";
REVOKE INSERT, UPDATE, DELETE ON TABLE schema_migrations FROM "{role}";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "{role}";
"""
        result = subprocess.run(
            [KUBE, "exec", "-i", "postgres-0", "--", "psql", "-X", "-q", "-v", "ON_ERROR_STOP=1",
             "-U", "ecommerce", "-d", database],
            input=sql, text=True, capture_output=True, check=False,
        )
        if result.returncode:
            raise SystemExit(f"Database role setup failed for {database}; inspect PostgreSQL locally without printing SQL")
        print(f"Scoped role ready for {database}", flush=True)


if __name__ == "__main__":
    {"secrets": initialize_secrets, "db-roles": create_database_accounts}[sys.argv[1]]()
