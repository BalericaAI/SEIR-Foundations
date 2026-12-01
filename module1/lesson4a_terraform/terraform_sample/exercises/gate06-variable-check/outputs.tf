# outputs.tf
# Gate 06 — Variables, Types, Validation and Locals
#
# Isolated validation exercise only. This directory has no backend, provider,
# or resource blocks — it previews the nine subnet CIDRs computed from your inputs.
#
# From this directory, run:
#   terraform init
#   terraform validate
#   terraform plan -input=false
#   terraform console    # then: local.vpc_cidr, local.public_subnets, exit
#
# Do NOT apply. Do NOT copy state or .terraform/ from the main project here.

output "network_preview" {
  value = {
    vpc      = local.vpc_cidr
    public   = local.public_subnets
    private1 = local.private1_subnets
    private2 = local.private2_subnets
  }
}
