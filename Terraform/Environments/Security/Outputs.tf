output "LogArchiveBucketName" {
  description = "S3 log archive bucket name -- referenced by all other environments"
  value       = module.AwsS3LogArchive.BucketName
}
output "LogArchiveBucketArn" {
  description = "S3 log archive bucket ARN"
  value       = module.AwsS3LogArchive.BucketArn
}
output "SecurityHubArn" {
  description = "Security Hub ARN for cross-account finding aggregation"
  value       = module.AwsSecurityHub.SecurityHubArn
}
