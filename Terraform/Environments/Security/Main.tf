provider "aws" {
  region  = var.AwsRegion
  profile = "ZeroTrust-Management"
}

module "AwsKmsPhiEncryption" {
  source              = "../../Modules/AwsKmsPhiEncryption"
  ProductionAccountId = var.SecurityAccountId
  Tags                = var.CommonTags
}

module "AwsS3LogArchive" {
  source           = "../../Modules/AwsS3LogArchive"
  SecurityAccountId = var.SecurityAccountId
  KmsPhiKeyArn     = module.AwsKmsPhiEncryption.PhiKeyArn
  LogRetentionDays = var.LogRetentionDays
  Tags             = var.CommonTags
}

module "AwsCloudTrailOrgWide" {
  source               = "../../Modules/AwsCloudTrailOrgWide"
  LogArchiveBucketName = module.AwsS3LogArchive.BucketName
  KmsPhiKeyArn         = module.AwsKmsPhiEncryption.PhiKeyArn
  Tags                 = var.CommonTags
}

module "AwsSecurityHub" {
  source = "../../Modules/AwsSecurityHub"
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
