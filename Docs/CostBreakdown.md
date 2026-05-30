# Cost breakdown — ZeroTrust-Compliant-PHI-HealthCloud

## Lab environment — estimated monthly cost

This architecture is designed to be deployed for learning and
destroyed after each session. The cost estimates below assume
minimal usage with resources torn down between sessions.

### AWS services

| Service | What it does | Monthly cost | Notes |
|---|---|---|---|
| VPC PrivateLink endpoint | Bedrock traffic stays off internet | $7.30 | $0.01/hr per AZ — **main cost** |
| KMS CMK | Encrypts all PHI data at rest | $1.00 | Per key per month |
| AWS Config | 3 compliance rules | $0.30 | Per active rule per region |
| Bedrock (Claude Sonnet) | AI claim processing | $0.50 - $3.00 | ~100 test claims |
| EC2 (t3.micro) | Packer build + Falco testing | $0.50 - $1.00 | Minutes per session |
| S3 | Log archive + TF state | $0.10 | Minimal storage |
| CloudTrail | Org-wide API logging | $0.00 | First trail is free |
| Lambda | Claim processor function | $0.00 | Free tier: 1M requests |
| GuardDuty | Threat detection | $0.00 | Free tier: 30 days |
| Security Hub | Finding aggregation | $0.00 | Free tier: 30 days |
| Macie | PHI/PII scanning | $0.00 | Free tier: 1 GB/month |
| Inspector | Vulnerability scanning | $0.00 | Free tier: 30 days |
| IAM Identity Center | SSO authentication | $0.00 | Always free |
| AWS Organizations | Multi-account management | $0.00 | Always free |
| **Total** | | **$10 - $15/mo** | **Destroy when idle** |

### Open-source tools (all free)

| Tool | Replaces | Annual savings |
|---|---|---|
| Prowler (CSPM) | Orca CSPM module | Part of $36-60K |
| Trivy (CWPP) | Orca CWPP module | Part of $36-60K |
| Checkov (IaC) | Orca IaC scanning | Part of $36-60K |
| Falco (runtime) | Orca runtime sensor | Part of $36-60K |
| **Total OSS** | **Orca Security** | **$36,000 - $60,000/yr** |

### Cost optimization tips

1. **Destroy the VPC endpoint** when not actively testing Bedrock
   — it is the only resource with meaningful hourly cost
2. **Use `make tf-destroy`** at the end of each session
3. **GuardDuty, Security Hub, Macie, Inspector** all have 30-day
   free trials — plan your lab work within that window
4. **Bedrock on-demand pricing** means you only pay per inference
   — no idle cost for the model itself
5. **S3 Intelligent-Tiering** on the log archive bucket will
   auto-move objects to cheaper storage classes

### Production cost estimate (if kept running 24/7)

For comparison, running this architecture continuously in production
would cost approximately $30-50/month in AWS services — still a
fraction of the $36K+ annual cost of a commercial CNAPP platform.

---

*See [Architecture.md](Architecture.md) for the full system design.*
