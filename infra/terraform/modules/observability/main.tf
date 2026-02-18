resource "aws_sns_topic" "alerts" {
  name = "${var.project}-alerts"
}

resource "aws_sns_topic_subscription" "slack" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "https"
  endpoint  = var.sns_slack_webhook
}

# Placeholder alarm for Kafka consumer lag metric to wire into autoscaling later.
resource "aws_cloudwatch_metric_alarm" "kafka_lag" {
  alarm_name          = "${var.project}-kafka-lag"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "KafkaLag"
  namespace           = "Custom/Kafka"
  period              = 60
  statistic           = "Average"
  threshold           = 10000
  alarm_actions       = [aws_sns_topic.alerts.arn]
}
