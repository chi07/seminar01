"""Read a Cloudflare tunnel token without echo and register the GKE connector."""
import getpass
import json
from pathlib import Path
import re
import subprocess

here = Path(__file__).resolve().parent
kube = str(here.parent / "kube.sh")
token = getpass.getpass("Cloudflare tunnel token: ")
if not re.fullmatch(r"[A-Za-z0-9_+/=-]+", token) or len(token) < 40:
    raise SystemExit("Invalid tunnel token format")
secret = {
    "apiVersion": "v1", "kind": "Secret",
    "metadata": {"name": "cloudflare-tunnel", "namespace": "smarttools"},
    "stringData": {"token": token},
}
subprocess.run([kube, "apply", "--server-side", "-f", "-"],
               input=json.dumps(secret), text=True, check=True)
subprocess.run([kube, "apply", "-f", str(here / "connector.yaml")], check=True)
subprocess.run([kube, "rollout", "status", "deployment/cloudflared", "--timeout=240s"], check=True)
