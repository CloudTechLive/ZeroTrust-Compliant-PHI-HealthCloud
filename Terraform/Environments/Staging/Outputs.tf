output "VpcId" {
  description = "Staging VPC ID"
  value       = module.AwsVpc.VpcId
}
output "PrivateSubnetIds" {
  description = "Staging private subnet IDs"
  value       = module.AwsVpc.PrivateSubnetIds
}
