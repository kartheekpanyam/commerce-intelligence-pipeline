variable "project" {
  type = string
}

variable "vpc_id" {
  type = string
}

variable "subnet_ids" {
  type = list(string)
}

variable "kafka_bootstrap" {
  type = string
}

variable "image_producer" {
  type = string
}

variable "image_stream" {
  type = string
}

variable "execution_role_arn" {
  type    = string
  default = "arn:aws:iam::<account>:role/ecsTaskExecutionRole"
}

variable "task_role_arn" {
  type    = string
  default = "arn:aws:iam::<account>:role/ecsTaskRole"
}

variable "region" {
  type    = string
  default = "us-east-1"
}
