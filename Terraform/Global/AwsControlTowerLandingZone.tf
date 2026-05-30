module "AwsControlTower" {
  source = "../Modules/AwsControlTower"

  ManagementAccountId = var.ManagementAccountId
  LogArchiveAccountId = var.SecurityAccountId
  AuditAccountId      = var.SecurityAccountId
  AwsRegion           = var.AwsRegion

  Tags = var.CommonTags
}
