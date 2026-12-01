# subnets.tf
# Gate 10 — VPC and Dynamic Subnet Creation
#
# Creates nine /24 subnets using for_each over the AZ-keyed maps from locals.tf.
# each.key is the AZ name; each.value.cidr and each.value.az come from the map.
# Example address: aws_subnet.public["us-east-1a"]
#
# Public subnets have map_public_ip_on_launch = true but are NOT Internet-reachable
# until Gate 11 attaches an IGW and default route.

resource "aws_subnet" "public" {
  for_each = local.public_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = true

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-public-${substr(each.key, -1, 1)}"
    Tier = "public"
  })
}

resource "aws_subnet" "private1" {
  for_each = local.private1_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = false

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private1-${substr(each.key, -1, 1)}"
    Tier = "private1"
  })
}

resource "aws_subnet" "private2" {
  for_each = local.private2_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = false

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private2-${substr(each.key, -1, 1)}"
    Tier = "private2"
  })
}
