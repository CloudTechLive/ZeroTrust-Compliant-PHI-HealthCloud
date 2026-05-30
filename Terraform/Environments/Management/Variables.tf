variable "ManagementAccountId" {
  description = "Management account ID -- org root"
  type        = string
}
variable "AwsRegion" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}
variable "CommonTags" {
  description = "Tags applied to all management account resources"
  type        = map(string)
  default = {
    Project     = "ZeroTrust-Compliant-PHI-HealthCloud"
    Environment = "Management"
    ManagedBy   = "Terraform"
    Compliance  = "HIPAA"
  }
}
