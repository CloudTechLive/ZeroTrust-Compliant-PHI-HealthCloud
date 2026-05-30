terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
  backend "s3" {
    bucket         = "example-zerotrust-terraform-state-use1"
    key            = "environments/security/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "ExampleZeroTrustTerraformStateLock"
    encrypt        = true
    kms_key_id     = "arn:aws:kms:us-east-1:444444444444:key/example-key-id"
  }
}
