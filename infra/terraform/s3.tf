resource "aws_s3_bucket" "bronze" {
  bucket = "lakehouse-bronze"
}

resource "aws_s3_bucket" "silver" {
  bucket = "lakehouse-silver"
}

resource "aws_s3_bucket" "gold" {
  bucket = "lakehouse-gold"
}

resource "aws_s3_bucket" "checkpoints" {
  bucket = "lakehouse-checkpoints"
}

resource "aws_glue_catalog_database" "bronze" {
  name = "bronze"
}

resource "aws_glue_catalog_database" "silver" {
  name = "silver"
}

resource "aws_glue_catalog_database" "gold" {
  name = "gold"
}
