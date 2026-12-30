#!/usr/bin/env bash

set -euo pipefail

echo "Checking Kubernetes connectivity..."
kubectl get nodes

if command -v terraform >/dev/null 2>&1; then
    echo "Terraform is already installed."
else
    echo "Installing Terraform..."

    # Remove the existing repo entry to avoid stale key errors
    rm -f /etc/apt/sources.list.d/hashicorp.list

    apt-get update
    apt-get install -y wget gnupg ca-certificates

    KEY_FILE=$(mktemp)
    trap 'rm -f "$KEY_FILE"' EXIT

    wget -qO "$KEY_FILE" https://apt.releases.hashicorp.com/gpg

    EXPECTED="D55C0D1AC78A8D8126CB631CFC9CA96ACA026560"

    ACTUAL=$(gpg --batch --show-keys --with-colons "$KEY_FILE" |
        awk -F: '$1 == "fpr" {print $10; exit}')

    if [[ "$ACTUAL" != "$EXPECTED" ]]; then
        echo "HashiCorp signing key verification failed."
        exit 1
    fi

    gpg --batch --yes --dearmor \
        -o /usr/share/keyrings/hashicorp-archive-keyring.gpg \
        "$KEY_FILE"

    chmod 644 /usr/share/keyrings/hashicorp-archive-keyring.gpg

    . /etc/os-release

    ARCH=$(dpkg --print-architecture)

    echo "deb [arch=$ARCH signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $VERSION_CODENAME main" \
        > /etc/apt/sources.list.d/hashicorp.list

    apt-get update
    apt-get install -y terraform
fi

echo "Verifying Terraform..."
terraform version

echo "Checking Kubernetes permissions..."
if ! kubectl auth can-i create namespaces --quiet; then
    echo "Insufficient permissions to create namespaces."
    exit 1
fi

echo "Environment setup completed."
