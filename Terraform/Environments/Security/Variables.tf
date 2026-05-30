variable "SecurityAccountId" {
  description = "Security tooling account ID"
  type        = string
}
variable "ManagementAccountId" {
  description = "Management account ID for CloudTrail org delivery"
  type        = string
}
variable "AwsRegion" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}
variable "LogRetentionDays" {
  description = "S3 log archive retention in days -- HIPAA minimum 2555 (7 years)"
  type        = number
  default     = 2555
}
variable "CommonTags" {
  description = "Tags applied to all security account resources"
  type        = map(string)
  default = {
    Project     = "ZeroTrust-Compliant-PHI-HealthCloud"
    Environment = "Security"
    ManagedBy   = "Terraform"
    Compliance  = "HIPAA"
  }
}
