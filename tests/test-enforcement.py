import json
import subprocess

DEV = "payments-dev"
QA = "payments-qa"
USER = f"system:serviceaccount:{DEV}:developer-demo"


def kubectl(*args, data=None):
    return subprocess.run(
        ["kubectl", *args],
        input=json.dumps(data) if data else None,
        capture_output=True,
        text=True,
    )


def require(condition, message):
    if not condition:
        raise RuntimeError(message)

    print(f"PASS: {message}")


def check_access(verb, resource, namespace, expected):
    result = kubectl(
        "auth", "can-i", verb, resource,
        "-n", namespace, f"--as={USER}"
    )

    require(
        result.stdout.strip() == expected,
        f"{verb} {resource} in {namespace}: {expected}",
    )


def pod(name, resources=None, secure=True, gated=False):
    container = {
        "name": "busybox",
        "image": "busybox:1.36",
        "command": ["sleep", "3600"],
    }

    spec = {
        "automountServiceAccountToken": False,
        "containers": [container],
    }

    if resources:
        container["resources"] = {
            "requests": resources,
            "limits": resources,
        }

    if secure:
        spec["securityContext"] = {
            "runAsNonRoot": True,
            "runAsUser": 1000,
            "seccompProfile": {"type": "RuntimeDefault"},
        }

        container["securityContext"] = {
            "allowPrivilegeEscalation": False,
            "capabilities": {"drop": ["ALL"]},
        }

    if gated:
        spec["schedulingGates"] = [
            {"name": "testing.example.com/hold"}
        ]

    return {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {
            "name": name,
            "namespace": QA,
            "labels": {"purpose": "enforcement-test"},
        },
        "spec": spec,
    }


def expect_rejection(manifest, reason):
    result = kubectl(
        "create", "--dry-run=server", "-f", "-",
        data=manifest,
    )

    require(
        result.returncode != 0 and reason in result.stderr,
        f"{manifest['metadata']['name']} rejected: {reason}",
    )


def main():
    context = kubectl("config", "current-context")

    require(
        context.stdout.strip() == "kind-terraform-ci",
        "Running against disposable CI cluster",
    )

    # RBAC
    check_access("list", "pods", DEV, "yes")
    check_access("create", "deployments", DEV, "yes")
    check_access("list", "pods", QA, "no")
    check_access("get", "secrets", DEV, "no")
    check_access("delete", "resourcequotas", DEV, "no")

    # Default resources and compliant pod admission
    result = kubectl(
        "create", "--dry-run=server", "-o", "json",
        "-f", "-", data=pod("default-resources")
    )

    require(result.returncode == 0, "Secure pod accepted")

    resources = json.loads(result.stdout)["spec"]["containers"][0]["resources"]

    require(
        resources["requests"] == {
            "cpu": "100m", "memory": "128Mi"
        },
        "Default resource requests applied",
    )

    require(
        resources["limits"] == {
            "cpu": "500m", "memory": "256Mi"
        },
        "Default resource limits applied",
    )

    # CPU and memory quota enforcement
    expect_rejection(
        pod("excess-cpu", {
            "cpu": "1500m", "memory": "128Mi"
        }),
        "exceeded quota",
    )

    expect_rejection(
        pod("excess-memory", {
            "cpu": "100m", "memory": "2048Mi"
        }),
        "exceeded quota",
    )

    # Pod Security Admission
    expect_rejection(
        pod("insecure-pod", secure=False),
        "violates PodSecurity",
    )

    # Pod count quota
    try:
        for i in range(5):
            result = kubectl(
                "create", "-f", "-",
                data=pod(
                    f"quota-test-{i}",
                    {"cpu": "10m", "memory": "16Mi"},
                    gated=True,
                ),
            )

            require(
                result.returncode == 0,
                f"Test pod {i + 1} accepted: {result.stderr}",
            )

        expect_rejection(
            pod("excess-pods", {
                "cpu": "10m", "memory": "16Mi"
            }),
            "exceeded quota",
        )

    finally:
        kubectl(
            "delete", "pods", "-n", QA,
            "-l", "purpose=enforcement-test",
            "--ignore-not-found=true",
        )

    print("All enforcement tests passed.")


if __name__ == "__main__":
    main()