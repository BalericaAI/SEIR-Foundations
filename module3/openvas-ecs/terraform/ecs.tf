# ECS on EC2 (not Fargate): ospd-openvas needs NET_ADMIN/NET_RAW and an
# unconfined seccomp profile, which Fargate does not allow.
#
# The Auto Scaling group sits at 0 instances. When a scan task is launched
# (by the schedule or `scanctl run`), ECS managed scaling starts one instance,
# places the task, and scales back to 0 once the task stops.

resource "aws_ecs_cluster" "this" {
  name = var.name_prefix

  setting {
    name  = "containerInsights"
    value = "disabled"
  }
}

data "aws_ssm_parameter" "ecs_ami" {
  name = "/aws/service/ecs/optimized-ami/amazon-linux-2023/recommended/image_id"
}

resource "aws_launch_template" "host" {
  name_prefix   = "${var.name_prefix}-host-"
  image_id      = data.aws_ssm_parameter.ecs_ami.value
  instance_type = var.instance_type

  iam_instance_profile {
    arn = aws_iam_instance_profile.host.arn
  }

  vpc_security_group_ids = [aws_security_group.host.id]

  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1 # tasks use the ECS credential endpoint, not IMDS
    http_endpoint               = "enabled"
  }

  block_device_mappings {
    device_name = "/dev/xvda"
    ebs {
      volume_size           = var.root_volume_size_gb
      volume_type           = "gp3"
      encrypted             = true
      delete_on_termination = true
    }
  }

  user_data = base64encode(<<-EOF
    #!/bin/bash
    cat >> /etc/ecs/ecs.config <<'CFG'
    ECS_CLUSTER=${aws_ecs_cluster.this.name}
    ECS_ENABLE_CONTAINER_METADATA=true
    ECS_IMAGE_PULL_BEHAVIOR=always
    ECS_CONTAINER_STOP_TIMEOUT=2m
    # Default dependency-resolution timeout (startTimeout) is 3m. Feed
    # containers can take longer than that to copy, so give them an hour.
    ECS_CONTAINER_START_TIMEOUT=60m
    CFG
  EOF
  )

  tag_specifications {
    resource_type = "instance"
    tags = {
      Name = "${var.name_prefix}-scan-host"
    }
  }
}

resource "aws_autoscaling_group" "host" {
  name_prefix           = "${var.name_prefix}-"
  vpc_zone_identifier   = var.subnet_ids
  min_size              = 0
  max_size              = 1
  desired_capacity      = 0
  protect_from_scale_in = true # ECS managed termination protection

  launch_template {
    id      = aws_launch_template.host.id
    version = aws_launch_template.host.latest_version
  }

  tag {
    key                 = "AmazonECSManaged"
    value               = "true"
    propagate_at_launch = true
  }

  lifecycle {
    ignore_changes = [desired_capacity] # owned by ECS managed scaling
  }
}

resource "aws_ecs_capacity_provider" "this" {
  name = "${var.name_prefix}-cp"

  auto_scaling_group_provider {
    auto_scaling_group_arn         = aws_autoscaling_group.host.arn
    managed_termination_protection = "ENABLED"

    managed_scaling {
      status                    = "ENABLED"
      target_capacity           = 100
      minimum_scaling_step_size = 1
      maximum_scaling_step_size = 1
    }
  }
}

resource "aws_ecs_cluster_capacity_providers" "this" {
  cluster_name       = aws_ecs_cluster.this.name
  capacity_providers = [aws_ecs_capacity_provider.this.name]

  default_capacity_provider_strategy {
    capacity_provider = aws_ecs_capacity_provider.this.name
    weight            = 1
    base              = 1
  }
}
