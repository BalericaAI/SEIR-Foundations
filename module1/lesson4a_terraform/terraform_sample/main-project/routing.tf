# routing.tf
# Gate 11 — Internet Gateway and Route Tables
#
# Creates: 1 IGW, 3 route tables, 1 public default route, 9 explicit associations.
# Total Gate 11 additions: 14 resources (all existing Gate 10 resources are unchanged).
#
# Route table summary after Gate 11:
#   balerica-public-rt:   local + 0.0.0.0/0 -> IGW
#   balerica-private1-rt: local only
#   balerica-private2-rt: local only
#   AWS main table:        local only (not managed; no lab subnets implicitly use it)
#
# Use standalone aws_route resources, not inline route blocks, to avoid
# perpetual differences from competing ownership.

resource "aws_internet_gateway" "balerica" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-igw"
  })
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-public-rt"
    Tier = "public"
  })
}

resource "aws_route_table" "private1" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private1-rt"
    Tier = "private1"
  })
}

resource "aws_route_table" "private2" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private2-rt"
    Tier = "private2"
  })
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.balerica.id
}

resource "aws_route_table_association" "public" {
  for_each = aws_subnet.public

  subnet_id      = each.value.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private1" {
  for_each = aws_subnet.private1

  subnet_id      = each.value.id
  route_table_id = aws_route_table.private1.id
}

resource "aws_route_table_association" "private2" {
  for_each = aws_subnet.private2

  subnet_id      = each.value.id
  route_table_id = aws_route_table.private2.id
}
