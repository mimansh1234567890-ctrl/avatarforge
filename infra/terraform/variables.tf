variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type    = string
  default = "prod"
}

variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "media_bucket_name" {
  type    = string
  default = "avatarforge-media-prod"
}

variable "gpu_dispatch_mode" {
  type    = string
  default = "runpod"
}

variable "runpod_api_key" {
  type      = string
  sensitive = true
  default   = ""
}

variable "modal_token_id" {
  type      = string
  sensitive = true
  default   = ""
}

variable "modal_token_secret" {
  type      = string
  sensitive = true
  default   = ""
}

variable "enable_eks_gpu" {
  type        = bool
  default     = false
  description = "Set true for Option B self-hosted AWS EKS Karpenter GPU nodes"
}
