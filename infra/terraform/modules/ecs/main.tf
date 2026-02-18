resource "aws_ecs_cluster" "this" {
  name = "${var.project}-ecs"
}

resource "aws_cloudwatch_log_group" "ecs" {
  name              = "/ecs/${var.project}"
  retention_in_days = 14
}

locals {
  common_env = [
    {
      name  = "KAFKA_BOOTSTRAP_SERVERS"
      value = var.kafka_bootstrap
    }
  ]
}

resource "aws_ecs_task_definition" "producer" {
  family                   = "${var.project}-producer"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arn

  container_definitions = jsonencode([
    {
      name      = "producer"
      image     = var.image_producer
      essential = true
      environment = concat(local.common_env, [
        { name = "KAFKA_TOPIC", value = "social.events" }
      ])
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.ecs.name
          awslogs-region        = var.region
          awslogs-stream-prefix = "producer"
        }
      }
    }
  ])
}

resource "aws_ecs_task_definition" "stream" {
  family                   = "${var.project}-stream"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "1024"
  memory                   = "2048"
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arn

  container_definitions = jsonencode([
    {
      name      = "stream"
      image     = var.image_stream
      essential = true
      environment = concat(local.common_env, [
        { name = "KAFKA_TOPIC", value = "social.events" }
      ])
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.ecs.name
          awslogs-region        = var.region
          awslogs-stream-prefix = "stream"
        }
      }
    }
  ])
}

resource "aws_ecs_service" "producer" {
  name            = "${var.project}-producer"
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.producer.arn
  desired_count   = 1
  launch_type     = "FARGATE"
  network_configuration {
    subnets         = var.subnet_ids
    assign_public_ip = false
  }
}
