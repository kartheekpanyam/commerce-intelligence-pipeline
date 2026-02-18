terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "network" {
  source              = "./modules/network"
  vpc_cidr            = var.vpc_cidr
  public_subnet_cidrs = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
}

module "kafka" {
  source              = "./modules/kafka"
  vpc_id              = module.network.vpc_id
  subnet_ids          = module.network.private_subnet_ids
  kafka_version       = "3.6.0"
  cluster_name        = "${var.project}-msk"
}

module "ecs" {
  source         = "./modules/ecs"
  project        = var.project
  vpc_id         = module.network.vpc_id
  subnet_ids     = module.network.private_subnet_ids
  kafka_bootstrap = module.kafka.bootstrap_brokers
  image_producer = var.image_producer
  image_stream   = var.image_stream
}

module "observability" {
  source        = "./modules/observability"
  project       = var.project
  sns_slack_webhook = var.sns_slack_webhook
}

output "kafka_bootstrap" {
  value = module.kafka.bootstrap_brokers
}
