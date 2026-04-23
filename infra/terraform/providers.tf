terraform {
  required_version = ">= 1.7"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.48"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  endpoints {
    s3   = "http://localhost:4566"
    glue = "http://localhost:4566"
    iam  = "http://localhost:4566"
  }
}

provider "azurerm" {
  features {}
  skip_provider_registration = true
}

# NOTE: the `databricks` provider block is committed for recruiter review —
# it requires a real workspace to apply. In local dev we run Delta on OSS Spark
# and don't invoke this provider.
provider "databricks" {
  host = "https://adb-example.0.azuredatabricks.net"
  # token pulled from env DATABRICKS_TOKEN
}
