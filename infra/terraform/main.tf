terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.60"
    }
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project     = "avatarforge"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

module "network" {
  source      = "./modules/network"
  environment = var.environment
  vpc_cidr    = var.vpc_cidr
}

module "data" {
  source             = "./modules/data"
  environment        = var.environment
  vpc_id             = module.network.vpc_id
  private_subnet_ids = module.network.private_subnet_ids
  db_password        = var.db_password
  media_bucket_name  = var.media_bucket_name
}

module "ecs_control_plane" {
  source               = "./modules/ecs_control_plane"
  environment          = var.environment
  vpc_id               = module.network.vpc_id
  public_subnet_ids    = module.network.public_subnet_ids
  private_subnet_ids   = module.network.private_subnet_ids
  media_bucket_arn     = module.data.media_bucket_arn
  media_bucket_name    = module.data.media_bucket_name
  database_url         = module.data.database_url
  redis_url            = module.data.redis_url
  gpu_dispatch_mode    = var.gpu_dispatch_mode
  runpod_api_key       = var.runpod_api_key
  modal_token_id       = var.modal_token_id
  modal_token_secret   = var.modal_token_secret
}

module "eks_gpu" {
  count              = var.enable_eks_gpu ? 1 : 0
  source             = "./modules/eks_gpu"
  environment        = var.environment
  vpc_id             = module.network.vpc_id
  private_subnet_ids = module.network.private_subnet_ids
}
