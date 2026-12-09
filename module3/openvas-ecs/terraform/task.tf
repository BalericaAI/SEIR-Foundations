# One task = the whole Greenbone Community Edition stack + a runner.
#
# Every run starts from empty, task-scoped Docker volumes. Feed data
# containers copy the current feeds in and exit, gvmd loads them, the runner
# waits for readiness, scans, exports reports to S3, and exits. Because the
# runner is the only essential container, its exit stops the task and the
# instance scales back to zero.
#
# Mirrors Greenbone's community docker-compose (feed release 24.10 layout,
# openvasd in Notus mode). gsa/gsad/nginx are left out (no UI), and so is
# pg-gvm-migrator (the database is always new, so nothing to migrate).
# Containers share one network namespace (awsvpc), so the compose service
# alias "openvasd" becomes 127.0.0.1.

locals {
  gb_tag = var.greenbone_image_tag
  reg    = local.greenbone_registry

  volumes = [
    "vt_data", "notus_data", "scap_data", "cert_data", "data_objects",
    "gpg_data", "redis_socket", "psql_data", "psql_socket", "gvmd_data",
    "gvmd_socket", "ospd_socket", "openvas_data", "openvas_log",
  ]

  feed_env = [{ name = "FEED_RELEASE", value = var.feed_release }]

  # Feed data containers: copy into a volume, then exit 0.
  feed_container = {
    essential         = false
    memoryReservation = 128
  }

  containers_base = [
    merge(local.feed_container, {
      name        = "vulnerability-tests"
      image       = "${local.reg}/vulnerability-tests"
      environment = local.feed_env
      mountPoints = [{ sourceVolume = "vt_data", containerPath = "/mnt" }]
    }),
    merge(local.feed_container, {
      name        = "notus-data"
      image       = "${local.reg}/notus-data"
      mountPoints = [{ sourceVolume = "notus_data", containerPath = "/mnt" }]
    }),
    merge(local.feed_container, {
      name        = "scap-data"
      image       = "${local.reg}/scap-data"
      mountPoints = [{ sourceVolume = "scap_data", containerPath = "/mnt" }]
    }),
    merge(local.feed_container, {
      name        = "cert-bund-data"
      image       = "${local.reg}/cert-bund-data"
      mountPoints = [{ sourceVolume = "cert_data", containerPath = "/mnt" }]
    }),
    merge(local.feed_container, {
      name        = "dfn-cert-data"
      image       = "${local.reg}/dfn-cert-data"
      mountPoints = [{ sourceVolume = "cert_data", containerPath = "/mnt" }]
      dependsOn   = [{ containerName = "cert-bund-data", condition = "SUCCESS" }]
    }),
    merge(local.feed_container, {
      name        = "data-objects"
      image       = "${local.reg}/data-objects"
      environment = local.feed_env
      mountPoints = [{ sourceVolume = "data_objects", containerPath = "/mnt" }]
    }),
    merge(local.feed_container, {
      name        = "report-formats"
      image       = "${local.reg}/report-formats"
      environment = local.feed_env
      mountPoints = [{ sourceVolume = "data_objects", containerPath = "/mnt" }]
      dependsOn   = [{ containerName = "data-objects", condition = "SUCCESS" }]
    }),
    merge(local.feed_container, {
      name        = "gpg-data"
      image       = "${local.reg}/gpg-data"
      mountPoints = [{ sourceVolume = "gpg_data", containerPath = "/mnt" }]
    }),

    # --- Core services ---
    {
      name              = "redis-server"
      image             = "${local.reg}/redis-server"
      essential         = false
      memoryReservation = 1024
      mountPoints       = [{ sourceVolume = "redis_socket", containerPath = "/run/redis/" }]
    },
    {
      name              = "pg-gvm"
      image             = "${local.reg}/pg-gvm:${local.gb_tag}"
      essential         = false
      memoryReservation = 1024
      mountPoints = [
        { sourceVolume = "psql_data", containerPath = "/var/lib/postgresql" },
        { sourceVolume = "psql_socket", containerPath = "/var/run/postgresql" },
      ]
    },
    {
      name              = "gvmd"
      image             = "${local.reg}/gvmd:${local.gb_tag}"
      essential         = false
      memoryReservation = 2048
      mountPoints = [
        { sourceVolume = "gvmd_data", containerPath = "/var/lib/gvm" },
        { sourceVolume = "scap_data", containerPath = "/var/lib/gvm/scap-data/" },
        { sourceVolume = "cert_data", containerPath = "/var/lib/gvm/cert-data" },
        { sourceVolume = "data_objects", containerPath = "/var/lib/gvm/data-objects/gvmd" },
        { sourceVolume = "vt_data", containerPath = "/var/lib/openvas/plugins" },
        { sourceVolume = "psql_data", containerPath = "/var/lib/postgresql" },
        { sourceVolume = "gvmd_socket", containerPath = "/run/gvmd" },
        { sourceVolume = "ospd_socket", containerPath = "/run/ospd" },
        { sourceVolume = "psql_socket", containerPath = "/var/run/postgresql" },
      ]
      dependsOn = [
        { containerName = "pg-gvm", condition = "START" },
        { containerName = "scap-data", condition = "SUCCESS" },
        { containerName = "cert-bund-data", condition = "SUCCESS" },
        { containerName = "dfn-cert-data", condition = "SUCCESS" },
        { containerName = "data-objects", condition = "SUCCESS" },
        { containerName = "report-formats", condition = "SUCCESS" },
        { containerName = "vulnerability-tests", condition = "SUCCESS" },
      ]
    },
    {
      name              = "configure-openvas"
      image             = "${local.reg}/openvas-scanner:${local.gb_tag}"
      essential         = false
      memoryReservation = 64
      entryPoint        = ["/bin/sh", "-c"]
      command = [join("\n", [
        "printf 'table_driven_lsc = yes\\nopenvasd_server = http://127.0.0.1:80\\n' > /mnt/openvas.conf",
        "sed 's/127/128/' /etc/openvas/openvas_log.conf | sed 's/gvm,/gvm,openvas/' > /mnt/openvas_log.conf",
        "chmod 644 /mnt/openvas.conf /mnt/openvas_log.conf",
        "touch /var/log/openvas/openvas.log && chmod 666 /var/log/openvas/openvas.log",
      ])]
      mountPoints = [
        { sourceVolume = "openvas_data", containerPath = "/mnt" },
        { sourceVolume = "openvas_log", containerPath = "/var/log/openvas" },
      ]
    },
    {
      name              = "openvasd"
      image             = "${local.reg}/openvas-scanner:${local.gb_tag}"
      essential         = false
      memoryReservation = 512
      environment = [
        { name = "OPENVASD_MODE", value = "service_notus" },
        { name = "GNUPGHOME", value = "/etc/openvas/gnupg" },
        { name = "LISTENING", value = "127.0.0.1:80" }, # task-local only
      ]
      mountPoints = [
        { sourceVolume = "openvas_data", containerPath = "/etc/openvas" },
        { sourceVolume = "openvas_log", containerPath = "/var/log/openvas" },
        { sourceVolume = "gpg_data", containerPath = "/etc/openvas/gnupg" },
        { sourceVolume = "notus_data", containerPath = "/var/lib/notus" },
      ]
      dependsOn = [
        { containerName = "configure-openvas", condition = "SUCCESS" },
        { containerName = "gpg-data", condition = "SUCCESS" },
        { containerName = "notus-data", condition = "SUCCESS" },
        { containerName = "vulnerability-tests", condition = "SUCCESS" },
      ]
    },
    {
      name              = "ospd-openvas"
      image             = "${local.reg}/ospd-openvas:${local.gb_tag}"
      essential         = false
      memoryReservation = 4096
      # Upstream uses cap_add NET_ADMIN/NET_RAW + seccomp/apparmor unconfined.
      # ECS can't set seccomp=unconfined via dockerSecurityOptions, so this
      # container runs privileged. It is the only privileged container, on a
      # single-purpose host that exists only for the duration of a scan.
      privileged = true
      command = [
        "ospd-openvas", "-f",
        "--config", "/etc/gvm/ospd-openvas.conf",
        "--notus-feed-dir", "/var/lib/notus/advisories",
        "-m", "666",
      ]
      mountPoints = [
        { sourceVolume = "gpg_data", containerPath = "/etc/openvas/gnupg" },
        { sourceVolume = "vt_data", containerPath = "/var/lib/openvas/plugins" },
        { sourceVolume = "notus_data", containerPath = "/var/lib/notus" },
        { sourceVolume = "ospd_socket", containerPath = "/run/ospd" },
        { sourceVolume = "redis_socket", containerPath = "/run/redis/" },
        { sourceVolume = "openvas_data", containerPath = "/etc/openvas/" },
        { sourceVolume = "openvas_log", containerPath = "/var/log/openvas" },
      ]
      dependsOn = [
        { containerName = "redis-server", condition = "START" },
        { containerName = "gpg-data", condition = "SUCCESS" },
        { containerName = "vulnerability-tests", condition = "SUCCESS" },
        { containerName = "notus-data", condition = "SUCCESS" },
        { containerName = "configure-openvas", condition = "SUCCESS" },
      ]
    },

    # --- Runner: the only essential container ---
    {
      name              = "runner"
      image             = "${aws_ecr_repository.runner.repository_url}:${var.runner_image_tag}"
      essential         = true
      memoryReservation = 256
      environment = [
        { name = "GVMD_SOCKET", value = "/run/gvmd/gvmd.sock" },
        # Default container admin account. GMP is exposed only on a Unix socket
        # inside this task, and the database is thrown away after every run.
        { name = "GVM_USERNAME", value = "admin" },
        { name = "GVM_PASSWORD", value = "admin" },
        { name = "TARGETS", value = join(",", var.scan_targets) },
        { name = "EXCLUDE_HOSTS", value = join(",", var.scan_exclude_hosts) },
        { name = "ALIVE_TEST", value = var.alive_test },
        { name = "SCAN_CONFIG_ID", value = var.scan_config_id },
        { name = "PORT_LIST_ID", value = var.port_list_id },
        { name = "MAX_HOSTS", value = tostring(var.max_hosts) },
        { name = "MAX_CHECKS", value = tostring(var.max_checks) },
        { name = "MAX_SCAN_HOURS", value = tostring(var.max_scan_hours) },
        { name = "MIN_QOD", value = tostring(var.min_qod) },
        { name = "S3_BUCKET", value = aws_s3_bucket.reports.bucket },
        { name = "S3_PREFIX", value = "reports" },
        { name = "SCAN_NAME", value = "${var.name_prefix}-scheduled" },
      ]
      mountPoints = [{ sourceVolume = "gvmd_socket", containerPath = "/run/gvmd" }]
      dependsOn = [
        { containerName = "gvmd", condition = "START" },
        { containerName = "ospd-openvas", condition = "START" },
        { containerName = "openvasd", condition = "START" },
      ]
    },
  ]

  container_definitions = [
    for c in local.containers_base : merge(c, {
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.scan.name
          "awslogs-region"        = local.region
          "awslogs-stream-prefix" = c.name
        }
      }
    })
  ]
}

resource "aws_ecs_task_definition" "scan" {
  family                   = "${var.name_prefix}-scan"
  requires_compatibilities = ["EC2"]
  network_mode             = "awsvpc"
  memory                   = var.task_memory_mib
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  container_definitions    = jsonencode(local.container_definitions)

  dynamic "volume" {
    for_each = toset(local.volumes)
    content {
      name = volume.value
      docker_volume_configuration {
        scope  = "task"
        driver = "local"
      }
    }
  }
}
