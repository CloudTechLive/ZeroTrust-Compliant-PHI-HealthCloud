output "VpcId" {
  description = "Production VPC ID"
  value       = module.AwsVpc.VpcId
}
output "PrivateSubnetIds" {
  description = "Production private subnet IDs"
  value       = module.AwsVpc.PrivateSubnetIds
}
output "BedrockEndpointId" {
  description = "Bedrock VPC endpoint ID"
  value       = module.AwsVpcBedrockEndpoint.EndpointId
}
output "BedrockInvokeRoleArn" {
  description = "IAM role ARN for Bedrock invocation"
  value       = module.AwsBedrockIamRole.BedrockInvokeRoleArn
}
output "PhiKeyArn" {
  description = "KMS CMK ARN for PHI encryption"
  value       = module.AwsKmsPhiEncryption.PhiKeyArn
  sensitive   = true
}
output "LogArchiveBucketName" {
  description = "S3 log archive bucket name"
  value       = var.LogArchiveBucketName
}
