provider "aws" {
  region  = var.AwsRegion
  profile = "ZeroTrust-JediMaster"
}

module "AwsKmsPhiEncryption" {
  source              = "../../Modules/AwsKmsPhiEncryption"
  ProductionAccountId = var.ProductionAccountId
  Tags                = var.CommonTags
}

module "AwsVpc" {
  source             = "../../Modules/AwsVpc"
  VpcCidr            = var.VpcCidr
  PrivateSubnetCidrs = var.PrivateSubnetCidrs
  AwsRegion          = var.AwsRegion
  Tags               = var.CommonTags
}

module "AwsVpcBedrockEndpoint" {
  source    = "../../Modules/AwsVpcBedrockEndpoint"
  VpcId     = module.AwsVpc.VpcId
  SubnetIds = module.AwsVpc.PrivateSubnetIds
  Tags      = var.CommonTags
}

module "AwsBedrockIamRole" {
  source          = "../../Modules/AwsBedrockIamRole"
  BedrockModelArn = var.BedrockModelArn
  VpcId           = module.AwsVpc.VpcId
  Tags            = var.CommonTags
}

module "AwsBedrockGuardrails" {
  source = "../../Modules/AwsBedrockGuardrails"
  Tags   = var.CommonTags
}

module "AwsLambdaClaimProcessor" {
  source         = "../../Modules/AwsLambdaClaimProcessor"
  BedrockRoleArn = module.AwsBedrockIamRole.BedrockInvokeRoleArn
  GuardrailId    = module.AwsBedrockGuardrails.GuardrailId
  SubnetIds      = module.AwsVpc.PrivateSubnetIds
  KmsPhiKeyArn   = module.AwsKmsPhiEncryption.PhiKeyArn
  Tags           = var.CommonTags
}

module "AwsCloudTrailOrgWide" {
  source               = "../../Modules/AwsCloudTrailOrgWide"
  LogArchiveBucketName = var.LogArchiveBucketName
  KmsPhiKeyArn         = module.AwsKmsPhiEncryption.PhiKeyArn
  Tags                 = var.CommonTags
}

module "AwsCloudWatchAlarms" {
  source = "../../Modules/AwsCloudWatchAlarms"
  Tags   = var.CommonTags
}

module "AwsConfigComplianceRules" {
  source = "../../Modules/AwsConfigComplianceRules"
  Tags   = var.CommonTags
}

module "AwsGuardDuty" {
  source = "../../Modules/AwsGuardDuty"
  Tags   = var.CommonTags
}

module "AwsMacie" {
  source = "../../Modules/AwsMacie"
  Tags   = var.CommonTags
}

module "AwsIamAccessAnalyzer" {
  source = "../../Modules/AwsIamAccessAnalyzer"
  Tags   = var.CommonTags
}

module "AwsSecurityHub" {
  source = "../../Modules/AwsSecurityHub"
  Tags   = var.CommonTags
}

module "AwsInspectorAmiScan" {
  source = "../../Modules/AwsInspectorAmiScan"
  Tags   = var.CommonTags
}
