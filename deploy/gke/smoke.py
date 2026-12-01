"""Check the ten application HTTP endpoints via localhost-only port forwards."""
import base64
from concurrent.futures import ThreadPoolExecutor
import http.client
import os
import signal
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
from urllib.parse import urlencode

from render import APPS, BACKENDS

KUBE = str(Path(__file__).resolve().with_name("kube.sh"))


def verify(task):
    index, app = task
    backend = app in BACKENDS
    name = f"{app}-service" if backend else app
    port = 18080 + index
    destination = 3000 if backend else (3006 if app == "storefront" else 4000)
    route = "/readyz" if backend else ("/login" if app == "dashboard" else "/")
    process = subprocess.Popen(
        [KUBE, "port-forward", "--address=127.0.0.1", f"service/{name}", f"{port}:{destination}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        for _ in range(45):
            if process.poll() is not None:
                raise RuntimeError(f"{name}: port-forward exited with {process.returncode}")
            try:
                with opener.open(f"http://127.0.0.1:{port}{route}", timeout=3) as response:
                    body = response.read()
                    if response.status != 200 or (not backend and b"SmartTools" not in body):
                        raise RuntimeError(f"{name}: unexpected response")
                    result = f"{name} {route}: {response.status}"
                    if app == "dashboard":
                        verify_admin_login(port)
                        result += "; admin login: PASS"
                    if app == "storefront":
                        with opener.open(f"http://127.0.0.1:{port}/api/products", timeout=5) as catalog:
                            if catalog.status != 200:
                                raise RuntimeError("storefront catalog API unavailable")
                        result += "; catalog API: 200"
                    return result
            except urllib.error.HTTPError as error:
                raise RuntimeError(f"{name} {route}: {error.code}") from error
            except urllib.error.URLError:
                time.sleep(1)
        raise RuntimeError(f"{name}: did not respond before timeout")
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
        process.communicate()


def verify_admin_login(port):
    encoded = subprocess.check_output(
        [KUBE, "get", "secret", "admin-bootstrap", "-o", "jsonpath={.data.password}"], text=True,
    )
    password = base64.b64decode(encoded).decode()
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
    try:
        connection.request("POST", "/auth/login",
                           urlencode({"email": "admin@smarttools.local", "password": password}),
                           {"Content-Type": "application/x-www-form-urlencoded"})
        response = connection.getresponse()
        if response.status != 303 or response.getheader("Location") != "/" or not response.getheader("Set-Cookie"):
            raise RuntimeError("dashboard admin login did not establish a session")
    finally:
        connection.close()


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as executor:
        for result in executor.map(verify, enumerate(APPS)):
            print(result, flush=True)
