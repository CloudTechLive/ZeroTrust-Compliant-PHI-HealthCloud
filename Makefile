.PHONY: sso-login sso-verify sso-logout \
        tf-init tf-plan tf-apply tf-destroy \
        tf-init-security tf-plan-security tf-apply-security \
        tf-init-staging tf-plan-staging tf-apply-staging \
        tf-init-management tf-plan-management tf-apply-management \
        packer-build ansible-lint \
        prowler-hipaa prowler-cis prowler-iam \
        checkov-scan trivy-scan \
        pre-commit-install security-check help

# SSO
sso-login:
	aws sso login --sso-session ZeroTrustHealthCloud

sso-verify:
	@echo "--- Management Account ---"
	@aws sts get-caller-identity --profile ZeroTrust-Management
	@echo "--- Staging Account ---"
	@aws sts get-caller-identity --profile ZeroTrust-BruceeLee
	@echo "--- Production Account ---"
	@aws sts get-caller-identity --profile ZeroTrust-JediMaster

sso-logout:
	aws sso logout

# Terraform - Production
tf-init:
	cd Terraform/Environments/Production && terraform init

tf-plan:
	cd Terraform/Environments/Production && terraform plan

tf-apply:
	cd Terraform/Environments/Production && terraform apply

tf-destroy:
	@echo "WARNING: This destroys all production resources."
	@read -p "Type DESTROY to confirm: " confirm && [ "$$confirm" = "DESTROY" ]
	cd Terraform/Environments/Production && terraform destroy

# Terraform - Security
tf-init-security:
	cd Terraform/Environments/Security && terraform init

tf-plan-security:
	cd Terraform/Environments/Security && terraform plan

tf-apply-security:
	cd Terraform/Environments/Security && terraform apply

# Terraform - Staging
tf-init-staging:
	cd Terraform/Environments/Staging && terraform init

tf-plan-staging:
	cd Terraform/Environments/Staging && terraform plan

tf-apply-staging:
	cd Terraform/Environments/Staging && terraform apply

# Terraform - Management
tf-init-management:
	cd Terraform/Environments/Management && terraform init

tf-plan-management:
	cd Terraform/Environments/Management && terraform plan

tf-apply-management:
	cd Terraform/Environments/Management && terraform apply

# Packer + Ansible
packer-build:
	cd Packer/Templates && packer build \
		-var-file="../Variables/AmazonLinux2023AmiVars.pkrvars.hcl" \
		AmazonLinux2023CisHardened.pkr.hcl

ansible-lint:
	ansible-lint Ansible/Playbooks/

# Prowler
prowler-hipaa:
	prowler aws \
		--compliance hipaa_aws \
		--profile ZeroTrust-JediMaster \
		--output-formats json html \
		--output-directory Security/Prowler/Output

prowler-cis:
	prowler aws \
		--compliance cis_level2_aws \
		--profile ZeroTrust-JediMaster \
		--output-formats json html \
		--output-directory Security/Prowler/Output

prowler-iam:
	prowler aws \
		--service iam \
		--profile ZeroTrust-JediMaster \
		--output-formats json \
		--output-directory Security/Prowler/Output

# Checkov
checkov-scan:
	checkov -d Terraform/ --framework terraform

# Trivy
trivy-scan:
	trivy fs Lambda/BedrockClaimProcessor --severity HIGH,CRITICAL

# Pre-commit
pre-commit-install:
	pre-commit install

# Security check before commit
security-check:
	@echo "Scanning for leaked credentials..."
	@grep -r "AKIA\|aws_secret\|aws_access_key_id\|password\s*=" \
		--include="*.tf" --include="*.yml" --include="*.yaml" \
		--include="*.json" --include="*.py" --include="*.sh" \
		. 2>/dev/null | grep -v ".git" || echo "Clean -- no credentials found."

# Help
help:
	@echo ""
	@echo "ZeroTrust-Compliant-PHI-HealthCloud"
	@echo ""
	@echo "  SSO"
	@echo "    make sso-login             Authenticate all SSO profiles"
	@echo "    make sso-verify            Verify all three account profiles"
	@echo "    make sso-logout            Log out of SSO"
	@echo ""
	@echo "  Terraform"
	@echo "    make tf-plan               Plan -- Production"
	@echo "    make tf-apply              Apply -- Production"
	@echo "    make tf-apply-security     Apply -- Security account first"
	@echo "    make tf-apply-staging      Apply -- Staging"
	@echo "    make tf-apply-management   Apply -- Management / org"
	@echo "    make tf-destroy            Destroy -- requires DESTROY confirmation"
	@echo ""
	@echo "  Build"
	@echo "    make packer-build          Build hardened AL2023 AMI"
	@echo "    make ansible-lint          Lint Ansible playbooks"
	@echo ""
	@echo "  Security scanning"
	@echo "    make prowler-hipaa         HIPAA compliance audit"
	@echo "    make prowler-cis           CIS Level 2 audit"
	@echo "    make prowler-iam           IAM-specific audit"
	@echo "    make checkov-scan          Terraform IaC scan"
	@echo "    make trivy-scan            Lambda dependency CVE scan"
	@echo "    make security-check        Pre-commit credential scan"
	@echo ""
