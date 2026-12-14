"""Deployer for a real cluster, through the docker / kubectl / minikube / kind command lines.

Progressive delivery with two Deployments behind one Service (deploy/k8s/):
    adult-income-stable  3 replicas  (current production)
    adult-income-canary  1 replica   (new version, ~25% of traffic while it is tested)
"""

import json
import os
import shlex
import subprocess
from pathlib import Path
from string import Template

from loguru import logger as log

MANIFESTS = Path(__file__).resolve().parents[4] / "deploy" / "k8s"
APP = "adult-income"

SMOKE_SCRIPT = """
import json, sys, time, urllib.request
sample = json.loads(sys.argv[1])
health = json.load(urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=5))
request = urllib.request.Request("http://127.0.0.1:8000/predict", method="POST",
    data=json.dumps({"records": sample}).encode(), headers={"Content-Type": "application/json"})
start = time.perf_counter()
answer = json.load(urllib.request.urlopen(request, timeout=10))
print(json.dumps({"healthy": health.get("status") == "ok", "version": answer["version"],
                  "predictions": answer["predictions"], "latency_ms": (time.perf_counter() - start) * 1000}))
"""


class KubectlDeployer:
    def __init__(self, context: str = "minikube", namespace: str = "agentops", cluster: str = "minikube",
                 stable_replicas: int = 3, timeout: str = "180s"):
        self.context, self.namespace, self.cluster = context, namespace, cluster
        self.stable_replicas, self.timeout = stable_replicas, timeout

    # ---- helpers ----
    def _run(self, *args: str, env: dict | None = None, stdin: str | None = None) -> str:
        log.info("$ " + shlex.join(args))
        result = subprocess.run(args, input=stdin, capture_output=True, text=True, env=env)
        if result.returncode != 0:
            raise RuntimeError(f"{args[0]} failed: {result.stderr.strip() or result.stdout.strip()}")
        return result.stdout

    def _kubectl(self, *args: str, stdin: str | None = None) -> str:
        return self._run("kubectl", "--context", self.context, "-n", self.namespace, *args, stdin=stdin)

    def _apply(self, manifest: str, **values) -> None:
        text = Template((MANIFESTS / manifest).read_text()).substitute(NAMESPACE=self.namespace, **values)
        self._kubectl("apply", "-f", "-", stdin=text)

    def _docker_env(self) -> dict:
        """Point docker at minikube's daemon, so the cluster sees the image without pulling."""
        env = dict(os.environ)
        if self.cluster == "minikube":
            output = self._run("minikube", "docker-env", "--shell", "bash")
            for line in output.splitlines():
                if line.startswith("export "):
                    key, _, value = line[len("export "):].partition("=")
                    env[key] = value.strip('"')
        return env

    def _deployment_exists(self, track: str) -> bool:
        result = subprocess.run(["kubectl", "--context", self.context, "-n", self.namespace, "get",
                                 "deployment", f"{APP}-{track}"], capture_output=True)
        return result.returncode == 0

    # ---- Deployer interface used by the release agent ----
    def build_and_push(self, build_dir: Path, image: str) -> None:
        env = self._docker_env()
        self._run("docker", "build", "-t", image, str(build_dir), env=env)
        if self.cluster == "kind":
            self._run("kind", "load", "docker-image", image)
            return
        try:  # registry addon on localhost:5000 inside minikube; the image is already on the node anyway
            self._run("docker", "push", image, env=env)
        except RuntimeError as error:
            log.warning(f"push to {image.split('/')[0]} failed, using the image already on the node: {error}")

    def deploy_canary(self, image: str) -> None:
        namespace = f"apiVersion: v1\nkind: Namespace\nmetadata:\n  name: {self.namespace}\n"
        self._run("kubectl", "--context", self.context, "apply", "-f", "-", stdin=namespace)
        self._apply("service.yaml")
        self._apply("deployment.yaml", TRACK="canary", REPLICAS=1, IMAGE=image)
        self._kubectl("rollout", "status", f"deployment/{APP}-canary", f"--timeout={self.timeout}")

    def smoke_test_canary(self, sample: list[dict]) -> dict:
        output = self._kubectl("exec", f"deployment/{APP}-canary", "--", "python", "-c", SMOKE_SCRIPT,
                               json.dumps(sample))
        return json.loads(output.strip().splitlines()[-1])

    def promote(self, image: str) -> None:
        if not self._deployment_exists("stable"):
            self._apply("deployment.yaml", TRACK="stable", REPLICAS=self.stable_replicas, IMAGE=image)
        else:
            self._kubectl("set", "image", f"deployment/{APP}-stable", f"model={image}")
        try:
            self._kubectl("rollout", "status", f"deployment/{APP}-stable", f"--timeout={self.timeout}")
        except RuntimeError:
            self._kubectl("rollout", "undo", f"deployment/{APP}-stable")  # back to the previous version
            raise

    def remove_canary(self) -> None:
        self._kubectl("delete", "deployment", f"{APP}-canary", "--ignore-not-found")
