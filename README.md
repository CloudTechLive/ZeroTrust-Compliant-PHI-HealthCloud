# ZeroTrust-Compliant-PHI-HealthCloud

> A production-grade AWS security reference architecture for
> HIPAA-regulated AI workloads — multi-account isolation,
> zero-trust networking, hardened compute, and continuous
> compliance monitoring. All infrastructure as code.

[![Terraform](https://img.shields.io/badge/Terraform-%3E%3D1.7-844FBA?logo=terraform)](https://www.terraform.io/)
[![AWS](https://img.shields.io/badge/AWS-Multi--Account-FF9900?logo=amazonaws)](https://aws.amazon.com/)
[![HIPAA](https://img.shields.io/badge/Compliance-HIPAA-0F6E56)](Docs/HipaaControlsMapping.md)
[![Prowler](https://img.shields.io/badge/CSPM-Prowler-185FA5)](https://github.com/prowler-cloud/prowler)
[![Checkov](https://img.shields.io/badge/IaC%20Scan-Checkov-854F0B)](https://www.checkov.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## What this project does

Healthcare organizations lose **tens of millions of dollars annually**
to denied insurance claims caused by missing information. AI can
pre-screen claims before submission — but processing Protected Health
Information (PHI) through AI models requires rigorous security controls.

This architecture provides a **complete, deployable reference** for:

- Running **AWS Bedrock (Claude)** against PHI data in a fully
  HIPAA-compliant environment
- **Multi-account isolation** using AWS Organizations with
  Control Tower and SCPs
- **Zero internet egress** — all Bedrock API calls route through
  VPC PrivateLink, never touching the public internet
- **CIS-hardened compute** via automated Packer + Ansible pipelines
- **Open-source CNAPP** replacing $36-60K/yr commercial tools with
  Prowler, Trivy, Checkov, and Falco at zero license cost

---

## Architecture overview

**Full interactive diagrams:** [Docs/Architecture.md](Docs/Architecture.md)

```mermaid
graph LR
    OKTA["Okta + MFA"] --> SSO["IAM Identity<br/>Center"]
    SSO --> MGMT["Management<br/>Account"]
    SSO --> PROD["Production<br/>Account"]
    SSO --> STG["Staging<br/>Account"]
    SSO --> SEC["Security<br/>Account"]

    PROD --> VPC["Private VPC<br/>No Internet"]
    VPC --> VPCE["PrivateLink<br/>Endpoint"]
    VPCE --> BED["AWS Bedrock<br/>Claude"]
    BED --> GR["Guardrails<br/>PHI Filter"]
    GR --> LAMBDA["Lambda<br/>Claim Processor"]

    SEC --> CT["CloudTrail<br/>Org-wide"]
    SEC --> S3["S3 Log Archive<br/>WORM 7yr"]
    SEC --> SH["Security Hub<br/>+ GuardDuty"]

    style OKTA fill:#534AB7,color:#fff
    style SSO fill:#185FA5,color:#fff
    style PROD fill:#0F6E56,color:#fff
    style SEC fill:#993C1D,color:#fff
    style BED fill:#534AB7,color:#fff
```

---

## Account structure

| Account | Purpose | Key services |
|---|---|---|
| **Management** | Org root | Control Tower, IAM Identity Center, SCPs |
| **Production** | Live PHI workloads | Bedrock, Lambda, KMS, VPC PrivateLink |
| **Staging** | Pre-prod validation | De-identified data, CI/CD deploy target |
| **Security** | Centralized security | CloudTrail, Log Archive, Security Hub, GuardDuty |
| **Sandbox** | Developer experiments | Isolated, no PHI access |

---

## Tech stack

| Layer | Tool | Purpose |
|---|---|---|
| Infrastructure as Code | **Terraform** >= 1.7 | All AWS resources |
| Configuration management | **Ansible** | CIS benchmark hardening |
| AMI hardening | **Packer** + Ansible CIS role | Golden image pipeline |
| Identity provider | **Okta** (free dev org) | SSO + MFA enforcement |
| AWS SSO | **IAM Identity Center** | Multi-account access |
| AI workload | **AWS Bedrock** (Claude) | PHI claim processing |
| CSPM | **Prowler** | 1000+ AWS misconfig checks |
| Vulnerability scanning | **Trivy** | AMI + dependency CVEs |
| IaC scanning | **Checkov** | Terraform pre-deploy checks |
| Runtime detection | **Falco** | eBPF syscall monitoring |
| CI/CD | **GitHub Actions** | 9 automated pipelines |

---

## Security controls — HIPAA mapping

| HIPAA requirement | Implementation |
|---|---|
| Access controls (164.312a) | Okta MFA + IAM Identity Center + least-privilege roles |
| Audit controls (164.312b) | Org-wide CloudTrail + CloudWatch alarms + immutable logs |
| Integrity (164.312c) | S3 Object Lock (WORM) + KMS CMK encryption |
| Transmission security (164.312e) | VPC PrivateLink — zero public internet |
| Encryption at rest | KMS CMK for S3, EBS, CloudTrail, Bedrock logs |
| Encryption in transit | TLS 1.2+ enforced on all endpoints |
| Minimum necessary | IAM role scoped to single model ARN + VPC condition |
| Breach notification | GuardDuty + CloudWatch + SNS email alerts |

---

## Estimated cost

| Category | Monthly cost | Notes |
|---|---|---|
| AWS services (lab) | **$10 - $15** | Destroy when not in use |
| Open-source tools | **$0** | Prowler, Trivy, Checkov, Falco |
| Commercial equivalent | **$3,000 - $5,000/mo** | Orca Security annual contract |

**Full breakdown:** [Docs/CostBreakdown.md](Docs/CostBreakdown.md)

---

## Getting started

```bash
# 1. Authenticate to all AWS accounts
make sso-login

# 2. Verify all three accounts respond
make sso-verify

# 3. Deploy Security account first (log archive)
make tf-apply-security

# 4. Deploy Management account (org structure)
make tf-apply-management

# 5. Deploy Staging
make tf-apply-staging

# 6. Deploy Production (Bedrock + Lambda)
make tf-apply

# 7. Run HIPAA compliance audit
make prowler-hipaa

# 8. Tear down when done
make tf-destroy
```

---

## Repository structure

```
ZeroTrust-Compliant-PHI-HealthCloud/
??? .github/Workflows/        9 CI/CD pipelines
??? Terraform/
?   ??? Modules/              20 reusable service modules
?   ??? Environments/         Management, Production, Staging, Security, Sandbox
?   ??? Global/               Org layout, IAM Identity Center, Control Tower
??? Ansible/                  CIS Level 1 hardening + Falco runtime
??? Packer/                   Amazon Linux 2023 hardened AMI
??? Lambda/                   Bedrock claim processor + tests
??? Security/                 Prowler, Checkov, Trivy, Falco configs
??? Docs/                     Architecture, runbooks, cost, compliance
```

---

## Security notice

All AWS account IDs, ARNs, SSO URLs, and credentials in this
repository are **placeholder values**. Real values are stored in
gitignored `terraform.tfvars` files that are never committed.

See each environment's `terraform.tfvars.example` for required structure.

---

## License

MIT

---

*Built by [CloudTechLive](https://github.com/CloudTechLive) | Full architecture: [Docs/Architecture.md](Docs/Architecture.md)*
