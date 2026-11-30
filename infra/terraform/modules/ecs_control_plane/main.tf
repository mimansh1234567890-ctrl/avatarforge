variable "environment" { type = string }
variable "vpc_id" { type = string }
variable "public_subnet_ids" { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "media_bucket_arn" { type = string }
variable "media_bucket_name" { type = string }
variable "database_url" {
  type      = string
  sensitive = true
}
variable "redis_url" { type = string }
variable "gpu_dispatch_mode" { type = string }
variable "runpod_api_key" {
  type      = string
  sensitive = true
}
variable "modal_token_id" {
  type      = string
  sensitive = true
}
variable "modal_token_secret" {
  type      = string
  sensitive = true
}

resource "aws_ecs_cluster" "this" {
  name = "avatarforge-${var.environment}"
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

resource "aws_security_group" "alb" {
  name   = "avatarforge-${var.environment}-alb-sg"
  vpc_id = var.vpc_id
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_lb" "this" {
  name               = "avatarforge-${var.environment}-alb"
  load_balancer_type = "application"
  subnets            = var.public_subnet_ids
  security_groups    = [aws_security_group.alb.id]
}

resource "aws_ecr_repository" "services" {
  for_each             = toset(["api", "web", "orchestrator", "compositor", "gpu-tts", "gpu-avatar", "gpu-dubbing", "gpu-streaming"])
  name                 = "avatarforge-${each.key}"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ssm_parameter" "database_url" {
  name  = "/avatarforge/${var.environment}/database_url"
  type  = "SecureString"
  value = var.database_url
}

resource "aws_ssm_parameter" "gpu_dispatch_mode" {
  name  = "/avatarforge/${var.environment}/gpu_dispatch_mode"
  type  = "String"
  value = var.gpu_dispatch_mode
}

resource "aws_iam_role" "ecs_task" {
  name = "avatarforge-${var.environment}-ecs-task"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "media_access" {
  name = "media-s3-access"
  role = aws_iam_role.ecs_task.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"]
      Resource = [var.media_bucket_arn, "${var.media_bucket_arn}/*"]
    }]
  })
}

output "alb_dns_name" { value = aws_lb.this.dns_name }
output "ecs_cluster_arn" { value = aws_ecs_cluster.this.arn }
