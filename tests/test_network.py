import time

from test_enforcement import kubectl, require, pod, DEV, QA

NAMESPACES = [DEV, QA]


def create_pod(namespace, name, command):
    manifest = pod(name, {
        "cpu": "10m",
        "memory": "16Mi",
    })

    manifest["metadata"]["namespace"] = namespace
    manifest["metadata"]["labels"] = {
        "purpose": "network-test"
    }

    manifest["spec"]["containers"][0]["command"] = command

    result = kubectl(
        "create", "-f", "-", data=manifest
    )

    require(result.returncode == 0, result.stderr or
            f"Created {namespace}/{name}")


def wait_for_pods(namespace):
    result = kubectl(
        "wait", "--for=condition=Ready",
        "pod", "-n", namespace,
        "-l", "purpose=network-test",
        "--timeout=120s",
    )

    require(
        result.returncode == 0,
        f"Network test pods ready in {namespace}: {result.stderr}",
    )


def server_ip(namespace):
    result = kubectl(
        "get", "pod", "network-server",
        "-n", namespace,
        "-o", "jsonpath={.status.podIP}",
    )

    require(result.returncode == 0 and result.stdout.strip(),
            f"Server IP available in {namespace}")

    return result.stdout.strip()


def connect(namespace, ip):
    return kubectl(
        "exec", "-n", namespace,
        "network-client", "--",
        "wget", "-T", "3", "-O", "-",
        f"http://{ip}:8080",
    )


def check_allowed(source, destination):
    ip = server_ip(destination)

    for _ in range(5):
        result = connect(source, ip)

        if result.returncode == 0 and "network-ok" in result.stdout:
            print(f"PASS: {source} -> {destination} allowed")
            return

        time.sleep(3)

    raise RuntimeError(
        f"Expected connectivity from {source} to {destination}"
    )


def check_blocked(source, destination):
    ip = server_ip(destination)

    for _ in range(3):
        result = connect(source, ip)

        require(
            result.returncode != 0
            and "timed out" in result.stderr.lower(),
            f"{source} -> {destination} blocked by timeout",
        )


def main():
    context = kubectl("config", "current-context")

    require(
        context.stdout.strip() == "kind-terraform-ci",
        "Running against disposable CI cluster",
    )

    try:
        for namespace in NAMESPACES:
            create_pod(
                namespace,
                "network-server",
                ["sh", "-c",
                 "echo network-ok > /tmp/index.html; "
                 "exec httpd -f -p 8080 -h /tmp"],
            )

            create_pod(
                namespace,
                "network-client",
                ["sleep", "3600"],
            )

            wait_for_pods(namespace)

        check_allowed(DEV, DEV)
        check_allowed(QA, QA)

        # Allow network policies time to take effect.
        time.sleep(5)

        check_blocked(DEV, QA)
        check_blocked(QA, DEV)

        # Confirm both servers are still reachable locally.
        check_allowed(DEV, DEV)
        check_allowed(QA, QA)

        for namespace in NAMESPACES:
            result = kubectl(
                "exec", "-n", namespace,
                "network-client", "--",
                "nslookup", "kubernetes.default.svc.cluster.local",
            )

            require(
                result.returncode == 0,
                f"DNS resolution allowed in {namespace}",
            )

        print("All network isolation tests passed.")

    finally:
        for namespace in NAMESPACES:
            kubectl(
                "delete", "pods", "-n", namespace,
                "-l", "purpose=network-test",
                "--ignore-not-found=true",
            )


if __name__ == "__main__":
    main()