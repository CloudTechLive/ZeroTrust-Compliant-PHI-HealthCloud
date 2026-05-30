variable "StagingAccountId" {
  description = "Staging account ID -- de-identified data only"
  type        = string
}
variable "AwsRegion" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}
variable "VpcCidr" {
  description = "CIDR block for the staging VPC"
  type        = string
  default     = "10.1.0.0/16"
}
variable "PrivateSubnetCidrs" {
  description = "CIDR blocks for private subnets"
  type        = list(string)
  default     = ["10.1.1.0/24", "10.1.2.0/24"]
}
variable "CommonTags" {
  description = "Tags applied to all staging resources"
  type        = map(string)
  default = {
    Project     = "ZeroTrust-Compliant-PHI-HealthCloud"
    Environment = "Staging"
    ManagedBy   = "Terraform"
    Compliance  = "HIPAA"
    DataClass   = "DeIdentified"
  }
}
