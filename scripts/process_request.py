import json
import re
import sys
from pathlib import Path

INVENTORY = Path("terraform.tfvars.json")


def parse_request(body):
    fields = {}
    current = None

    for line in body.splitlines():
        if line.startswith("### "):
            current = line[4:].strip()

            if current in fields:
                raise ValueError("Duplicate request field")

            fields[current] = []
        elif current:
            fields[current].append(line)

    return {
        key: "\n".join(value).strip()
        for key, value in fields.items()
    }


def validate_request(fields):
    required = [
        "Team name",
        "Environment",
        "CPU quota (millicores)",
        "Memory quota (MiB)",
        "Maximum pods",
        "Business justification",
        "Confirmation",
    ]

    for field in required:
        if not fields.get(field):
            raise ValueError(f"Missing field: {field}")

    team = fields["Team name"]
    environment = fields["Environment"]

    if not re.fullmatch(r"[a-z0-9]([-a-z0-9]*[a-z0-9])?", team):
        raise ValueError("Invalid team name")

    if environment not in ("dev", "qa", "uat"):
        raise ValueError("Invalid environment")

    name = f"{team}-{environment}"

    if len(name) > 63 or name.startswith("kube-"):
        raise ValueError("Invalid namespace name")

    cpu = int(fields["CPU quota (millicores)"])
    memory = int(fields["Memory quota (MiB)"])
    pods = int(fields["Maximum pods"])

    if cpu < 500 or memory < 256 or pods < 1:
        raise ValueError("Requested resources are below minimum limits")

    if not re.search(r"(?im)^- \[x\]", fields["Confirmation"]):
        raise ValueError("Request confirmation is missing")

    return name, {
        "team": team,
        "environment": environment,
        "cpu_millicores": cpu,
        "memory_mib": memory,
        "max_pods": pods,
    }


def main():
    issue = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))

    if issue.get("state") != "open" or "pull_request" in issue:
        raise ValueError("An open environment request is required")

    fields = parse_request(issue.get("body") or "")
    name, config = validate_request(fields)

    data = json.loads(INVENTORY.read_text(encoding="utf-8"))

    if name in data["environments"]:
        raise ValueError(f"Environment already exists: {name}")

    data["environments"][name] = config

    INVENTORY.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Request validated: {name}")
    print("Environment inventory updated")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as error:
        sys.exit(f"Request rejected: {error}")