# outputs.tf
# Gate 10 — VPC and Dynamic Subnet Creation (vpc_id, vpc_cidr, subnet maps)
# Gate 11 — Internet Gateway and Route Tables (igw, route table IDs)
# Gate 12 — Security Groups and EC2 Deployment (instance, SG, application_url)
#
# Outputs are recorded in Terraform state. Do not publish them indiscriminately;
# they can contain infrastructure identifiers. application_url uses HTTP (not TLS).

# ── Gate 10 ───────────────────────────────────────────────────────────────────

output "vpc_id" {
  description = "Terraform-managed Balerica VPC ID"
  value       = aws_vpc.balerica.id
}

output "vpc_cidr" {
  description = "Balerica VPC IPv4 CIDR"
  value       = aws_vpc.balerica.cidr_block
}

output "public_subnet_ids" {
  description = "Map of AZ to public subnet ID"
  value       = { for az, subnet in aws_subnet.public : az => subnet.id }
}

output "private1_subnet_ids" {
  description = "Map of AZ to private-1 subnet ID"
  value       = { for az, subnet in aws_subnet.private1 : az => subnet.id }
}

output "private2_subnet_ids" {
  description = "Map of AZ to private-2 subnet ID"
  value       = { for az, subnet in aws_subnet.private2 : az => subnet.id }
}

# ── Gate 11 ───────────────────────────────────────────────────────────────────

output "internet_gateway_id" {
  description = "Balerica VPC Internet Gateway ID"
  value       = aws_internet_gateway.balerica.id
}

output "public_route_table_id" {
  description = "Public route table ID"
  value       = aws_route_table.public.id
}

output "private1_route_table_id" {
  description = "Private-1 route table ID"
  value       = aws_route_table.private1.id
}

output "private2_route_table_id" {
  description = "Private-2 route table ID"
  value       = aws_route_table.private2.id
}

# ── Gate 12 ───────────────────────────────────────────────────────────────────

output "instance_id" {
  description = "Balerica Bank EC2 instance ID"
  value       = aws_instance.balerica_bank.id
}

output "instance_public_ip" {
  description = "Balerica Bank EC2 public IPv4 address (can change on stop/start)"
  value       = aws_instance.balerica_bank.public_ip
}

output "instance_private_ip" {
  description = "Balerica Bank EC2 private IPv4 address"
  value       = aws_instance.balerica_bank.private_ip
}

output "instance_subnet_id" {
  description = "Subnet the Balerica Bank instance is running in"
  value       = aws_instance.balerica_bank.subnet_id
}

output "security_group_id" {
  description = "Balerica Bank application security group ID"
  value       = aws_security_group.balerica_app.id
}

output "application_url" {
  description = "Balerica Bank HTTP URL (unencrypted — lab only)"
  value       = "http://${aws_instance.balerica_bank.public_ip}:${var.application_port}"
}
