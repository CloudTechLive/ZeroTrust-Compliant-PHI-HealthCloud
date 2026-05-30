provider "aws" {
  region  = var.AwsRegion
  profile = "ZeroTrust-BruceeLee"
}

module "AwsVpc" {
  source             = "../../Modules/AwsVpc"
  VpcCidr            = var.VpcCidr
  PrivateSubnetCidrs = var.PrivateSubnetCidrs
  AwsRegion          = var.AwsRegion
  Tags               = var.CommonTags
}

module "AwsGuardDuty" {
  source = "../../Modules/AwsGuardDuty"
  Tags   = var.CommonTags
}

module "AwsConfigComplianceRules" {
  source = "../../Modules/AwsConfigComplianceRules"
  Tags   = var.CommonTags
}
