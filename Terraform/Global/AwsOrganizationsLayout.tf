module "AwsOrganizations" {
  source = "../Modules/AwsOrganizations"

  ManagementAccountId = var.ManagementAccountId
  ProductionAccountId = var.ProductionAccountId
  StagingAccountId    = var.StagingAccountId
  SecurityAccountId   = var.SecurityAccountId
  SandboxAccountId    = var.SandboxAccountId

  Tags = var.CommonTags
}
