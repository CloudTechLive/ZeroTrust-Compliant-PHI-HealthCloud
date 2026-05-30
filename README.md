# ZeroTrust-Compliant-PHI-HealthCloud

A production-grade AWS security reference architecture for HIPAA-regulated
AI workloads. Demonstrates end-to-end cloud security engineering across
identity, network isolation, hardened compute, Bedrock PHI protection,
and continuous compliance monitoring using open-source tooling.

Built as a portfolio project by [CloudTechLive](https://github.com/CloudTechLive).

---

## What this demonstrates

- AWS Organizations multi-account layout with Control Tower, OUs, and SCPs
- Okta SSO to IAM Identity Center SCIM provisioning with MFA enforcement
- Fully private VPC with AWS Bedrock PrivateLink endpoint -- zero internet egress
- CIS Level 1 hardened AMIs via Packer and Ansible on Amazon Linux 2023
- HIPAA-aware Bedrock claim processing with Guardrails and scoped IAM
- Org-wide CloudTrail with immutable S3 log archive and KMS CMK encryption
- CloudWatch anomaly alarms -- root login, IAM key usage, Bedrock rate spikes
- Open source CNAPP: Prowler (CSPM) / Trivy (CWPP) / Checkov (IaC) / Falco (runtime)

---

## Architecture

See [Docs/Architecture.md](Docs/Architecture.md)

---

## Tech stack

| Layer | Tool |
|---|---|
| Infrastructure as Code | Terraform >= 1.7 |
| Configuration management | Ansible |
| AMI hardening | Packer + Ansible CIS role |
| Identity provider | Okta (free developer org) |
| AWS SSO | IAM Identity Center |
| AI workload | AWS Bedrock (Claude) |
| CSPM | Prowler |
| Vuln scanning | Trivy |
| IaC scanning | Checkov |
| Runtime detection | Falco |
| CI/CD | GitHub Actions |

---

## Account structure

| Account | Purpose | Profile |
|---|---|---|
| Management | Org root, Control Tower, IAM Identity Center | ZeroTrust-Management |
| Production | Live PHI workloads, Bedrock, Lambda | ZeroTrust-JediMaster |
| Staging | De-identified data, pre-prod validation | ZeroTrust-BruceeLee |
| Security | CloudTrail, log archive, Security Hub, GuardDuty | ZeroTrust-Management |
| Sandbox | Developer experiments, security research | isolated |

---

## Repository structure

```
ZeroTrust-Compliant-PHI-HealthCloud/
+-- .github/Workflows/        GitHub Actions pipelines
+-- Terraform/
¦   +-- Modules/              Reusable modules per AWS service
¦   +-- Environments/         Per-account environment composition
¦   +-- Global/               Org-level resources
+-- Ansible/                  CIS hardening and Falco roles
+-- Packer/                   Hardened AMI build templates
+-- Lambda/                   Bedrock claim processor
+-- Security/                 Prowler, Checkov, Trivy, Falco configs
+-- Docs/                     Architecture, runbooks, compliance docs
```

---

## Getting started

1. Configure AWS SSO: see [Docs/Runbooks/DeployManagementAccount.md](Docs/Runbooks/DeployManagementAccount.md)
2. Authenticate: `make sso-login`
3. Verify all accounts: `make sso-verify`
4. Deploy Security account first: `make tf-apply-security`
5. Deploy Production: `make tf-apply`

---

## Security notice

All AWS account IDs, ARNs, SSO URLs, and credentials in this repository
are placeholder values. Real values are stored in gitignored
terraform.tfvars files that are never committed.

See each environment terraform.tfvars.example for required structure.

---

## License

MIT
