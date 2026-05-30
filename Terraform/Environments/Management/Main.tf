provider "aws" {
  region  = var.AwsRegion
  profile = "ZeroTrust-Management"
}

module "AwsOrganizations" {
  source = "../../Modules/AwsOrganizations"

  ManagementAccountId = var.ManagementAccountId
  ProductionAccountId = "222222222222"
  StagingAccountId    = "333333333333"
  SecurityAccountId   = "444444444444"
  SandboxAccountId    = "555555555555"

  Tags = var.CommonTags
}

module "AwsIamIdentityCenter" {
  source = "../../Modules/AwsIamIdentityCenter"

  SsoInstanceArn      = "arn:aws:sso:::instance/ssoins-exampleinstanceid"
  ManagementAccountId = var.ManagementAccountId
  ProductionAccountId = "222222222222"
  StagingAccountId    = "333333333333"
  SecurityAccountId   = "444444444444"
  SsoUserIds          = ["example-sso-user-id-00000000-0000-0000-0000-000000000000"]

  Tags = var.CommonTags
}
