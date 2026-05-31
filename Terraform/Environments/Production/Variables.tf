variable "ProductionAccountId" {
  description = "Production account ID -- PHI workload account"
  type        = string
}
variable "AwsRegion" {
  description = "AWS region -- must match BAA-covered region"
  type        = string
  default     = "us-east-1"
}
variable "VpcCidr" {
  description = "CIDR block for the production VPC"
  type        = string
  default     = "10.0.0.0/16"
}
variable "PrivateSubnetCidrs" {
  description = "CIDR blocks for private subnets across two AZs"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24"]
}
variable "KmsPhiKeyArn" {
  description = "ARN of the KMS CMK for PHI encryption"
  type        = string
}
variable "BedrockModelArn" {
  description = "ARN of the Bedrock model approved for PHI workloads"
  type        = string
  default     = "arn:aws:bedrock:us-east-1::foundation-model/us.anthropic.claude-sonnet-4-5-20250929-v1:0"
}
variable "LogArchiveBucketName" {
  description = "S3 log archive bucket in the Security account"
  type        = string
}
variable "CommonTags" {
  description = "Tags applied to all production resources"
  type        = map(string)
  default = {
    Project     = "ZeroTrust-Compliant-PHI-HealthCloud"
    Environment = "Production"
    ManagedBy   = "Terraform"
    Compliance  = "HIPAA"
    DataClass   = "PHI"
  }
}
