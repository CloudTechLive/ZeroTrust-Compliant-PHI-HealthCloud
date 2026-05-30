# Architecture — ZeroTrust-Compliant-PHI-HealthCloud

A HIPAA-compliant, multi-account AWS security reference architecture
for AI-powered healthcare claim processing using AWS Bedrock.

---

## Executive summary

This project builds a production-grade AWS environment that processes
Protected Health Information (PHI) through AI models while maintaining
full HIPAA compliance, zero-trust network isolation, and continuous
security monitoring using open-source tooling.

**Business problem:** Healthcare organizations lose tens of millions of
dollars annually to denied insurance claims caused by missing information.
AI can pre-screen claims before submission, flagging missing fields and
predicting denial likelihood — but processing PHI through AI requires
rigorous security controls.

**This architecture solves:** secure PHI handling through Bedrock,
multi-account isolation, hardened compute, and continuous compliance
monitoring — all deployed as infrastructure-as-code.

---

## AWS Organizations — account structure

```mermaid
graph TD
    Root["<b>AWS Organizations Root</b><br/>Management Account<br/>Control Tower + IAM Identity Center"]
    Root --> WOU["<b>Workloads OU</b>"]
    Root --> SOU["<b>Security OU</b>"]
    Root --> SBOU["<b>Sandbox OU</b>"]
    Root --> SUOU["<b>Suspended OU</b>"]

    WOU --> PROD["<b>Production</b><br/>Live PHI + Bedrock<br/>Lambda Claim Processor<br/>KMS CMK Encryption"]
    WOU --> STG["<b>Staging</b><br/>De-identified Data<br/>Pre-prod Validation<br/>CI/CD Deploy Target"]

    SOU --> SEC["<b>Security Tooling</b><br/>GuardDuty + Security Hub<br/>Macie + IAM Analyzer<br/>Prowler Scans"]
    SOU --> LOG["<b>Log Archive</b><br/>CloudTrail (org-wide)<br/>S3 WORM + Object Lock<br/>7yr HIPAA Retention"]
    SOU --> AUDIT["<b>Audit</b><br/>AWS Config Aggregator<br/>Compliance Reports<br/>Read-only Access"]
    SOU --> SECTEST["<b>Security Testing</b><br/>Pen Testing<br/>Prompt Injection Tests<br/>AMI CIS Validation"]

    SBOU --> DEV["<b>Developer Sandbox</b><br/>Individual Experiments<br/>No PHI Access<br/>Isolated"]

    SUOU --> QUAR["<b>Quarantined</b><br/>SCPs Deny All<br/>Offboarding Hold"]

    style Root fill:#534AB7,color:#fff,stroke:#3C3489
    style WOU fill:#185FA5,color:#fff,stroke:#0C447C
    style SOU fill:#993C1D,color:#fff,stroke:#712B13
    style SBOU fill:#5F5E5A,color:#fff,stroke:#444441
    style SUOU fill:#5F5E5A,color:#fff,stroke:#444441
    style PROD fill:#0F6E56,color:#fff,stroke:#085041
    style STG fill:#854F0B,color:#fff,stroke:#633806
    style SEC fill:#993C1D,color:#fff,stroke:#712B13
    style LOG fill:#993C1D,color:#fff,stroke:#712B13
    style AUDIT fill:#993C1D,color:#fff,stroke:#712B13
    style SECTEST fill:#993C1D,color:#fff,stroke:#712B13
    style DEV fill:#5F5E5A,color:#fff,stroke:#444441
    style QUAR fill:#5F5E5A,color:#fff,stroke:#444441
```

---

## Bedrock PHI claim processing — request flow

Every API call to Bedrock passes through 7 security checkpoints before
reaching the model. No PHI travels over the public internet.

```mermaid
sequenceDiagram
    participant App as Lambda<br/>Claim Processor
    participant IAM as IAM Role<br/>Scoped to Model ARN
    participant VPC as VPC Endpoint<br/>PrivateLink
    participant SAN as Input Sanitizer<br/>Injection Defense
    participant GIN as Bedrock Guardrails<br/>Input Filter
    participant BED as AWS Bedrock<br/>Claude Model
    participant GOUT as Bedrock Guardrails<br/>Output Filter
    participant CW as CloudWatch<br/>Metadata Only
    participant CT as CloudTrail<br/>API Audit Log

    App->>IAM: Assume role (STS short-lived)
    IAM->>VPC: Route via PrivateLink (no internet)
    VPC->>SAN: Sanitize claim document
    SAN->>GIN: Guardrails evaluate input
    GIN->>BED: InvokeModel (us-east-1 only)
    BED->>GOUT: Guardrails evaluate response
    GOUT->>App: Return denial risk + missing fields
    App->>CW: Log metadata (no raw PHI)
    IAM->>CT: Full API call audit trail

    Note over VPC: All traffic stays on<br/>AWS backbone — zero<br/>public internet exposure
    Note over GIN,GOUT: PII/PHI anonymization<br/>Denied topics filter<br/>Prompt injection block
    Note over CW: request_id, latency,<br/>model_id, score only<br/>Never raw claim text
```

---

## Network isolation — zero internet egress

```mermaid
graph LR
    subgraph PROD_VPC["Production VPC — 10.0.0.0/16"]
        subgraph PRIV_1["Private Subnet AZ-1<br/>10.0.1.0/24"]
            LAMBDA["Lambda<br/>Claim Processor"]
        end
        subgraph PRIV_2["Private Subnet AZ-2<br/>10.0.2.0/24"]
            LAMBDA2["Lambda<br/>(failover)"]
        end
        VPCE["VPC Endpoint<br/>PrivateLink<br/>bedrock-runtime"]
        SG["Security Group<br/>443 inbound from<br/>Lambda SG only"]
    end

    LAMBDA --> VPCE
    LAMBDA2 --> VPCE
    VPCE --> SG
    SG --> BEDROCK["AWS Bedrock<br/>us-east-1"]

    IGW["Internet Gateway"]
    NAT["NAT Gateway"]

    IGW -.-x|"DOES NOT EXIST"| PROD_VPC
    NAT -.-x|"DOES NOT EXIST"| PROD_VPC

    style PROD_VPC fill:#E6F1FB,stroke:#185FA5
    style PRIV_1 fill:#E1F5EE,stroke:#0F6E56
    style PRIV_2 fill:#E1F5EE,stroke:#0F6E56
    style VPCE fill:#EEEDFE,stroke:#534AB7
    style SG fill:#FAEEDA,stroke:#854F0B
    style BEDROCK fill:#534AB7,color:#fff,stroke:#3C3489
    style IGW fill:#FCEBEB,stroke:#A32D2D
    style NAT fill:#FCEBEB,stroke:#A32D2D
```

---

## Hardened AMI pipeline — Packer + Ansible + CIS

```mermaid
graph LR
    GH["GitHub Actions<br/>Push to main"] --> PACK["Packer Build<br/>Amazon Linux 2023<br/>Base AMI"]
    PACK --> ANS["Ansible CIS Role<br/>Level 1 Benchmark"]
    ANS --> SSM["Install SSM Agent<br/>+ AWS CLI"]
    SSM --> AMI["Golden AMI<br/>CIS Hardened"]
    AMI --> TRIVY["Trivy Scan<br/>CVE Check"]
    TRIVY --> INSP["AWS Inspector<br/>Validate Findings"]
    INSP -->|"0 CRITICAL"| APPROVE["AMI Approved<br/>Tagged for Production"]
    INSP -->|"CRITICAL found"| REJECT["Build Fails<br/>AMI Not Tagged"]

    style GH fill:#5F5E5A,color:#fff
    style PACK fill:#185FA5,color:#fff
    style ANS fill:#534AB7,color:#fff
    style SSM fill:#534AB7,color:#fff
    style AMI fill:#0F6E56,color:#fff
    style TRIVY fill:#854F0B,color:#fff
    style INSP fill:#854F0B,color:#fff
    style APPROVE fill:#0F6E56,color:#fff
    style REJECT fill:#A32D2D,color:#fff
```

**CIS Level 1 controls applied:**
- SSH root login disabled, password auth disabled
- auditd enabled with comprehensive ruleset
- Unnecessary services removed (cups, avahi, etc.)
- Kernel parameters hardened (sysctl)
- File permissions tightened (umask 027)
- Unused network protocols disabled

---

## Identity architecture — Okta + IAM Identity Center

```mermaid
graph TD
    OKTA["<b>Okta</b><br/>Identity Provider<br/>MFA Enforced"] -->|"SCIM 2.0<br/>User + Group Sync"| IAM_IC["<b>IAM Identity Center</b><br/>AWS SSO Portal"]

    IAM_IC --> PS1["Permission Set:<br/>AdministratorAccess"]
    IAM_IC --> PS2["Permission Set:<br/>PowerUserAccess"]
    IAM_IC --> PS3["Permission Set:<br/>ReadOnlyAccess"]

    PS1 --> MGMT["Management<br/>Account"]
    PS1 --> PROD_A["Production<br/>Account"]
    PS2 --> STG_A["Staging<br/>Account"]
    PS3 --> SEC_A["Security<br/>Account"]

    OKTA -->|"Sign-On Policy"| MFA["MFA Required<br/>Okta Verify<br/>8hr Session"]

    style OKTA fill:#534AB7,color:#fff
    style IAM_IC fill:#185FA5,color:#fff
    style PS1 fill:#0F6E56,color:#fff
    style PS2 fill:#854F0B,color:#fff
    style PS3 fill:#5F5E5A,color:#fff
    style MFA fill:#993C1D,color:#fff
```

**Zero long-lived credentials.** No IAM user access keys exist anywhere.
All authentication flows through Okta MFA to IAM Identity Center,
producing short-lived STS tokens that expire after 1 hour.

---

## Security monitoring stack — open-source CNAPP

This architecture replaces commercial CNAPP tools (Orca, Wiz) with
an equivalent open-source stack at zero license cost.

```mermaid
graph TD
    subgraph OSS["Open Source CNAPP Stack — $0 License Cost"]
        PROWLER["<b>Prowler</b><br/>CSPM<br/>1000+ AWS checks<br/>HIPAA framework"]
        TRIVY_S["<b>Trivy</b><br/>CWPP<br/>AMI + container<br/>CVE scanning"]
        CHECKOV["<b>Checkov</b><br/>IaC Scanning<br/>Terraform pre-deploy<br/>1000+ policies"]
        FALCO["<b>Falco</b><br/>Runtime Detection<br/>eBPF syscall monitor<br/>Live threat alerts"]
    end

    subgraph AWS_SEC["AWS Native Security — Free Tier"]
        GD["GuardDuty<br/>Threat Detection"]
        SH["Security Hub<br/>Finding Aggregation"]
        MACIE["Macie<br/>PHI/PII Discovery"]
        IAA["IAM Access Analyzer<br/>Permission Analysis"]
        INSP_S["Inspector<br/>Vuln Management"]
        CONFIG["AWS Config<br/>Compliance Drift"]
    end

    subgraph AUDIT["Centralized Audit"]
        CT_S["CloudTrail<br/>Org-wide API Logs"]
        CW_S["CloudWatch Alarms<br/>Root Login + Anomalies"]
        S3_S["S3 Log Archive<br/>WORM + 7yr Retention"]
    end

    PROWLER --> SH
    TRIVY_S --> SH
    GD --> SH
    MACIE --> SH
    IAA --> SH
    INSP_S --> SH
    CONFIG --> SH
    CT_S --> S3_S
    CW_S -->|"SNS Alert"| ALERT["Email / Slack<br/>Notification"]

    style OSS fill:#E1F5EE,stroke:#0F6E56
    style AWS_SEC fill:#E6F1FB,stroke:#185FA5
    style AUDIT fill:#FAECE7,stroke:#993C1D
```

---

## CI/CD pipeline — GitHub Actions

```mermaid
graph LR
    PR["Pull Request"] --> CHKV["Checkov<br/>IaC Scan"]
    PR --> TRIV["Trivy<br/>Dependency Scan"]
    PR --> ALINT["Ansible Lint<br/>Syntax Check"]
    PR --> TFPLAN["Terraform<br/>Plan"]

    CHKV -->|"Pass"| MERGE["Merge to Main"]
    TRIV -->|"Pass"| MERGE
    ALINT -->|"Pass"| MERGE
    TFPLAN -->|"Review"| MERGE

    MERGE --> TFAPPLY["Terraform<br/>Apply"]
    MERGE --> PACKER["Packer Build<br/>Hardened AMI"]
    PACKER --> TRIV2["Trivy<br/>AMI Scan"]

    SCHEDULE["Weekly Schedule"] --> PROWL["Prowler<br/>HIPAA Audit"]

    MANUAL["Manual Trigger"] --> DESTROY["Terraform<br/>Destroy"]
    DESTROY -->|"Type DESTROY"| CONFIRM["Confirmed<br/>Teardown"]

    style PR fill:#5F5E5A,color:#fff
    style MERGE fill:#0F6E56,color:#fff
    style CHKV fill:#854F0B,color:#fff
    style TRIV fill:#854F0B,color:#fff
    style ALINT fill:#534AB7,color:#fff
    style TFPLAN fill:#185FA5,color:#fff
    style TFAPPLY fill:#185FA5,color:#fff
    style PACKER fill:#185FA5,color:#fff
    style TRIV2 fill:#854F0B,color:#fff
    style PROWL fill:#993C1D,color:#fff
    style DESTROY fill:#A32D2D,color:#fff
    style CONFIRM fill:#A32D2D,color:#fff
```

---

## Deployment sequence

Environments must be deployed in dependency order. Security account
first (it creates the log archive bucket that all other accounts
reference), then production last.

```mermaid
graph TD
    S1["<b>Step 1</b><br/>Security Account<br/>Log Archive + KMS +<br/>Security Hub + GuardDuty"]
    S2["<b>Step 2</b><br/>Management Account<br/>Organizations + OUs +<br/>SCPs + IAM Identity Center"]
    S3["<b>Step 3</b><br/>Staging Account<br/>VPC + de-identified data +<br/>CI/CD deploy target"]
    S4["<b>Step 4</b><br/>Production Account<br/>VPC + Bedrock endpoint +<br/>Lambda + Guardrails"]
    S5["<b>Step 5</b><br/>Verify<br/>make prowler-hipaa +<br/>make sso-verify"]

    S1 --> S2 --> S3 --> S4 --> S5

    style S1 fill:#993C1D,color:#fff
    style S2 fill:#534AB7,color:#fff
    style S3 fill:#854F0B,color:#fff
    style S4 fill:#0F6E56,color:#fff
    style S5 fill:#185FA5,color:#fff
```

---

## Cost breakdown — lab environment

Estimated monthly cost for running this architecture as a practice lab,
assuming resources are destroyed after use. All open-source tools are
free.

| Component | Service | Estimated cost | Notes |
|---|---|---|---|
| Bedrock inference | Claude Sonnet on-demand | ~$0.50 - $3.00 | Per 100 test claims |
| VPC endpoint | PrivateLink (bedrock-runtime) | ~$7.30/mo | $0.01/hr per AZ |
| Lambda | Claim processor function | ~$0.00 | Free tier covers it |
| S3 | Log archive + Terraform state | ~$0.10/mo | Minimal storage |
| KMS | Customer-managed key | ~$1.00/mo | Per key per month |
| CloudTrail | Org-wide trail | ~$0.00 | First trail free |
| GuardDuty | Threat detection | ~$0.00 - $2.00 | Free tier 30 days |
| Security Hub | Finding aggregation | ~$0.00 | Free tier 30 days |
| Macie | S3 PHI scanning | ~$0.00 | Free tier 1GB/mo |
| Inspector | AMI vulnerability scan | ~$0.00 | Free tier 30 days |
| EC2 (temp) | Packer AMI build + Falco test | ~$0.50 - $1.00 | t3.micro, minutes only |
| AWS Config | Compliance rules | ~$0.30/mo | Per rule per region |
| **Total estimated** | | **~$10 - $15/mo** | **Destroy when not in use** |

| Open source tool | License | Cost |
|---|---|---|
| Prowler | Apache 2.0 | Free |
| Trivy | Apache 2.0 | Free |
| Checkov | Apache 2.0 | Free |
| Falco | Apache 2.0 | Free |
| Terraform | BSL 1.1 | Free |
| Ansible | GPL 3.0 | Free |
| Packer | BSL 1.1 | Free |
| **Commercial equivalent** | **Orca Security** | **$36,000 - $60,000/yr** |

> **Tear down after each session.** Run `make tf-destroy` to avoid
> ongoing charges. The VPC endpoint ($7.30/mo) is the only meaningful
> cost if left running.

---

## HIPAA controls mapping

| HIPAA requirement | How this architecture addresses it |
|---|---|
| Access controls (164.312a) | IAM Identity Center + Okta MFA, least-privilege IAM roles |
| Audit controls (164.312b) | Org-wide CloudTrail, CloudWatch alarms, immutable S3 logs |
| Integrity controls (164.312c) | S3 Object Lock (WORM), KMS CMK encryption at rest |
| Transmission security (164.312e) | VPC PrivateLink (no internet), TLS 1.2+ enforced |
| Person/entity auth (164.312d) | Okta MFA + SCIM provisioning, no shared credentials |
| BAA requirement | AWS Artifact BAA covers Bedrock in us-east-1 |
| Encryption at rest | KMS CMK for S3, EBS, CloudTrail, Bedrock invocation logs |
| Encryption in transit | PrivateLink + TLS — PHI never traverses public internet |
| Minimum necessary | Bedrock IAM role scoped to single model ARN + VPC condition |
| Breach notification | GuardDuty + CloudWatch alarms + SNS email alerts |

---

## Tech stack at a glance

```mermaid
mindmap
  root(("ZeroTrust<br/>PHI<br/>HealthCloud"))
    Infrastructure
      Terraform
      Packer
      Ansible
      GitHub Actions
    Identity
      Okta SSO
      IAM Identity Center
      MFA Enforcement
      SCIM Provisioning
    Network
      Private VPC
      PrivateLink
      No IGW / No NAT
      SG to SG Rules
    AI Workload
      AWS Bedrock
      Claude Model
      Guardrails
      PHI Sanitizer
    Security
      Prowler CSPM
      Trivy CWPP
      Checkov IaC
      Falco Runtime
    Compliance
      HIPAA Controls
      CIS Benchmarks
      CloudTrail Audit
      7yr Log Retention
    Encryption
      KMS CMK
      S3 Object Lock
      TLS 1.2+
      At Rest + In Transit
```

---

*Last updated: 2026-05-30 | Built by [CloudTechLive](https://github.com/CloudTechLive)*
