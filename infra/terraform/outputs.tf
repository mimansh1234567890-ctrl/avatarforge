output "alb_dns_name" {
  value = module.ecs_control_plane.alb_dns_name
}

output "cloudfront_domain" {
  value = module.data.cloudfront_domain
}

output "media_bucket_name" {
  value = module.data.media_bucket_name
}
