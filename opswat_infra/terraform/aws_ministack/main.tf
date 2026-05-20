terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true

  endpoints {
    s3  = "http://localhost:4566"
    ssm = "http://localhost:4566"
    iam = "http://localhost:4566"
  }
}

resource "aws_s3_bucket" "cto_hub_data" {
  bucket = "cto-hub-data-bucket"
}

resource "aws_ssm_parameter" "cto_hub_config" {
  name  = "/cto-hub/config"
  type  = "String"
  value = "{\"theme\": \"dark\", \"version\": \"1.0.0\"}"
}

output "bucket_name" {
  value = aws_s3_bucket.cto_hub_data.bucket
}

output "ssm_parameter_name" {
  value = aws_ssm_parameter.cto_hub_config.name
}
