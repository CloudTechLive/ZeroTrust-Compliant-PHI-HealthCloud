variable "ManagementAccountId" {
  description = "AWS account ID for the management / org root account"
  type        = string
}
variable "ProductionAccountId" {
  description = "AWS account ID for the production PHI workload account"
  type        = string
}
variable "StagingAccountId" {
  description = "AWS account ID for staging / de-identified data account"
  type        = string
}
variable "SecurityAccountId" {
  description = "AWS account ID for centralized security tooling account"
  type        = string
}
variable "SandboxAccountId" {
  description = "AWS account ID for developer sandbox account"
  type        = string
}
variable "SsoInstanceArn" {
  description = "ARN of the IAM Identity Center SSO instance"
  type        = string
}
variable "SsoUserIds" {
  description = "List of IAM Identity Center user IDs to assign to accounts"
  type        = list(string)
}
variable "AwsRegion" {
  description = "Primary AWS region for all resources"
  type        = string
  default     = "us-east-1"
}
variable "CommonTags" {
  description = "Tags applied to all resources"
  type        = map(string)
  default = {
    Project    = "ZeroTrust-Compliant-PHI-HealthCloud"
    ManagedBy  = "Terraform"
    Compliance = "HIPAA"
    Owner      = "CloudTechLive"
  }
}
