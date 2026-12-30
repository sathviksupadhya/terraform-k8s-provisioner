import json
import os
import subprocess
import tempfile
from pathlib import Path

from test_enforcement import kubectl, require

NAME = "lifecycle-dev"
MODULE = f'module.namespace["{NAME}"]'


def run(*args, capture=False):
    return subprocess.run(
        args,
        check=True,
        text=True,
        capture_output=capture,
    )


def check_plan(plan, action, count):
    result = run(
        "terraform", "show", "-json", str(plan),
        capture=True,
    )

    data = json.loads(result.stdout)

    changes = [
        resource
        for resource in data["resource_changes"]
        if resource["change"]["actions"] != ["no-op"]
    ]

    require(
        len(changes) == count
        and all(
            resource["address"].startswith(MODULE + ".")
            and resource["change"]["actions"] == [action]
            for resource in changes
        ),
        f"Plan contains only {count} expected {action} actions",
    )


def main():
    context = kubectl("config", "current-context")

    require(
        os.getenv("GITHUB_ACTIONS") == "true"
        and context.stdout.strip() == "kind-terraform-ci",
        "Running against disposable CI cluster",
    )

    inventory = json.loads(
        Path("terraform.tfvars.json").read_text()
    )

    require(
        NAME not in inventory["environments"],
        "Lifecycle test namespace is not in approved inventory",
    )

    approved = set(inventory["environments"])

    inventory["environments"][NAME] = {
        "team": "lifecycle",
        "environment": "dev",
        "cpu_millicores": 500,
        "memory_mib": 512,
        "max_pods": 3,
    }

    with tempfile.TemporaryDirectory() as directory:
        variables = Path(directory) / "test.tfvars.json"
        plan = Path(directory) / "lifecycle.tfplan"

        variables.write_text(json.dumps(inventory))

        # Create temporary environment
        run(
            "terraform", "plan",
            f"-var-file={variables}",
            f"-out={plan}", "-input=false",
        )

        check_plan(plan, "create", 7)

        run("terraform", "apply", "-input=false", str(plan))

        # Introduce configuration drift
        run(
            "kubectl", "label", "namespace", NAME,
            "team=manual-change", "--overwrite",
        )

        run(
            "terraform", "plan",
            f"-var-file={variables}",
            f"-out={plan}", "-input=false",
        )

        check_plan(plan, "update", 1)

        # Restore desired configuration
        run("terraform", "apply", "-input=false", str(plan))

        label = run(
            "kubectl", "get", "namespace", NAME,
            "-o", "jsonpath={.metadata.labels.team}",
            capture=True,
        )

        require(
            label.stdout.strip() == "lifecycle",
            "Terraform corrected configuration drift",
        )

        # Return to approved inventory
        run(
            "terraform", "plan",
            f"-out={plan}", "-input=false",
        )

        check_plan(plan, "delete", 7)

        run("terraform", "apply", "-input=false", str(plan))

        namespaces = run(
            "kubectl", "get", "namespaces",
            "-o", "json", capture=True,
        )

        existing = {
            item["metadata"]["name"]
            for item in json.loads(namespaces.stdout)["items"]
        }

        require(
            NAME not in existing,
            "Lifecycle namespace successfully removed",
        )

        require(
            approved.issubset(existing),
            "All approved environments preserved",
        )

    print("All lifecycle tests passed.")


if __name__ == "__main__":
    main()