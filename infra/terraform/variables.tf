variable "project" {
  type        = string
  description = "Project name prefix"
  default     = "commerce-intel"
}

variable "aws_region" {
  type        = string
  description = "AWS region"
  default     = "us-east-1"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.11.0/24", "10.0.12.0/24"]
}

variable "image_producer" {
  type        = string
  description = "ECR image for Kafka producer"
}

variable "image_stream" {
  type        = string
  description = "ECR image for stream consumer"
}

variable "sns_slack_webhook" {
  type        = string
  description = "Slack webhook URL for alerts"
}
