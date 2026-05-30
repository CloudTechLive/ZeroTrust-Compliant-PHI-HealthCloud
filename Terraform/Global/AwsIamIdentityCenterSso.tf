module "AwsIamIdentityCenter" {
  source = "../Modules/AwsIamIdentityCenter"

  SsoInstanceArn      = var.SsoInstanceArn
  ManagementAccountId = var.ManagementAccountId
  ProductionAccountId = var.ProductionAccountId
  StagingAccountId    = var.StagingAccountId
  SecurityAccountId   = var.SecurityAccountId
  SsoUserIds          = var.SsoUserIds

  Tags = var.CommonTags
}
