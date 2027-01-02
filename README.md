# Terraform Kubernetes Environment Provisioner

A self-service infrastructure provisioning platform that simplifies the creation and management of isolated Kubernetes environments for application teams.

Instead of manually creating namespaces, resource quotas, access permissions and network policies for each team, infrastructure requirements are submitted through GitHub and managed as code.

Each request is validated and converted into a pull request. GitHub Actions tests the proposed infrastructure on a temporary Kubernetes cluster before approval.

The platform is designed to deploy approved configurations to a persistent Kubernetes cluster on OCI, with Terraform remote state, state locking and controlled infrastructure changes.

## Try the Project

### Environment Requests

[Request a Kubernetes Environment](https://github.com/sathviksupadhya/terraform-k8s-provisioner/issues/new/choose)

Submit infrastructure requirements through GitHub. Requests are processed by a maintainer, validated, converted into pull requests and tested before merging.

### Interactive Provisioning Lab

[Launch the Killercoda Lab](https://killercoda.com/sathviksupadhya/scenario/terraform-k8s-provisioner)

Provision the latest approved environment configuration on a temporary Kubernetes cluster using Terraform. Explore namespaces, resource quotas, RBAC and network policies without installing any software locally.

## Architecture

```mermaid
flowchart TD
    A[Team Environment Request] --> B[GitHub Issue Form]
    B --> C[Request Processing Workflow]
    C --> D[Python Validation]
    D --> E[Automated Pull Request]
    E --> F[Terraform CI]
    F --> G[Kind Integration Tests]
    G --> H[Review and Merge]
    H --> I[Approved Environment Inventory]
    I --> J[Killercoda Interactive Lab]
    I -. Planned CD .-> K[Terraform Deployment]
    K -.-> L[OCI K3s Cluster]
    K -.-> M[OCI Object Storage]
```

## Features

- Configuration-driven Kubernetes environment provisioning
- Reusable Terraform modules
- Automated environment request processing
- Automated pull request creation and retry handling
- CPU, memory and pod count quotas
- Namespace-scoped RBAC
- Network isolation with DNS access
- Container resource defaults and pod security
- Automated infrastructure and security testing
- Configuration drift detection and correction
- Environment decommissioning
- Remote Terraform state with locking and versioning

## Environment Request Workflow

1. A team submits an environment request through GitHub Issues.
2. A maintainer triggers the request processing workflow.
3. The request is validated and the environment inventory is updated in a new pull request.
4. GitHub Actions provisions and tests the configuration on a temporary Kubernetes cluster.
5. The pull request is reviewed and merged into the protected main branch.

New environments are provisioned from configuration without modifying the underlying Terraform modules.

[Request an Environment](https://github.com/sathviksupadhya/terraform-k8s-provisioner/issues/new/choose)

## Example Configuration

```json
{
  "environments": {
    "analytics-dev": {
      "team": "analytics",
      "environment": "dev",
      "cpu_millicores": 1500,
      "memory_mib": 2048,
      "max_pods": 8
    }
  }
}
```

Each environment receives its own namespace, resource quota, limit range, service account, RBAC configuration and network policy.

## CI/CD

The CI pipeline uses GitHub Actions and Kind to validate infrastructure changes against a temporary Kubernetes cluster.

Automated tests cover:

- Terraform validation and provisioning
- RBAC permissions
- Resource quota enforcement
- Pod security
- Network isolation and DNS resolution
- Drift detection and reconciliation
- Environment decommissioning

The planned CD pipeline deploys approved configurations to a persistent K3s cluster on OCI.

## Cloud Infrastructure and State Management

OCI infrastructure is managed through a separate Terraform configuration covering networking, security and compute.

Terraform remote state is stored in a private OCI Object Storage bucket with versioning and state locking.

| Environment | Kubernetes | State Storage |
|---|---|---|
| GitHub Actions | Kind | Temporary local state |
| Killercoda | Kubeadm | Temporary local state |
| OCI | K3s (planned) | OCI Object Storage |

## Repository Structure

```text
terraform-k8s-provisioner/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
├── infrastructure/
│   └── oci/
├── modules/
│   └── namespace/
├── scripts/
├── tests/
├── main.tf
├── variables.tf
├── providers.tf
├── outputs.tf
├── versions.tf
└── terraform.tfvars.json
```

## Getting Started

Run the following commands on a disposable Kubernetes cluster with a configured kubeconfig.

```bash
git clone https://github.com/sathviksupadhya/terraform-k8s-provisioner.git
cd terraform-k8s-provisioner

bash scripts/bootstrap.sh

terraform init
terraform validate
terraform plan -out=lab.tfplan
terraform apply lab.tfplan
```

Verify the provisioned environments:

```bash
kubectl get namespaces -l managed-by=terraform
terraform output
```

Clean up the test environment:

```bash
terraform destroy
```

## Technologies

- Terraform
- Kubernetes
- Python
- Bash
- GitHub Actions
- Kind
- Killercoda
- Oracle Cloud Infrastructure


## Author

Sathvik S Upadhya

[GitHub](https://github.com/sathviksupadhya) |
[Killercoda](https://killercoda.com/sathviksupadhya)