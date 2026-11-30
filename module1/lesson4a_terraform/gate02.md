# SEIR Foundations — Module 1
## Special Lab 4A — Terraform Foundations
### Gate 02 — Terraform Architecture and Providers

**Prerequisite:** Gate 01 — Declarative versus Imperative Programming  
**Estimated duration:** 60–75 minutes  
**Deployment requirement:** None. All examples are instructional. Do not execute an apply during this gate.

---

## 1. Learning objectives

By the end of this gate, you must be able to explain:

- Terraform Core, providers, resources and data sources.
- How HCL becomes AWS API operations.
- The difference between a provider and a backend.
- Resource addresses, dependency graphs and unknown values.
- Authentication, authorization and provider version management.
- How configuration, state and actual infrastructure interact during planning and deployment.
- Why Terraform is not a replacement for cloud engineering knowledge.

## 2. Terraform is not AWS

Terraform is an infrastructure management tool. HCL is the configuration language commonly used to describe infrastructure. Terraform Core evaluates configuration and coordinates operations; providers implement platform-specific interactions.

AWS does not receive your HCL files and interpret them. Terraform and its AWS provider translate the desired configuration into supported operations against AWS APIs.

In Lab 4, you used Bash and the AWS CLI. The AWS CLI authenticated to AWS and submitted API requests. Terraform uses a different client and management model, but AWS still enforces its service rules, quotas and IAM permissions.

| Component | Responsibility |
|---|---|
| HCL | Describe desired infrastructure |
| Terraform CLI | Accept commands from the engineer |
| Terraform Core | Evaluate configuration, build dependencies, plan and coordinate changes |
| Provider | Implement resource schemas and platform-specific operations |
| AWS API | Authorize and execute supported AWS operations |
| Backend | Store state and coordinate locking where supported |

```mermaid
flowchart TD
    E[Engineer] --> C[Terraform CLI]
    H[HCL configuration] --> T[Terraform Core]
    C --> T
    T <--> P[AWS provider]
    P <--> A[AWS APIs]
    A <--> R[VPC, subnets, EC2]
    T <--> S[S3 state backend]
```

The provider and backend are separate components. Both may communicate with AWS, but they have different responsibilities.

## 3. Terraform Core

Terraform Core is responsible for interpreting the configuration, evaluating expressions, resolving references, constructing a dependency graph, coordinating providers and tracking managed infrastructure through state.

Core does not need to implement every cloud service API itself. It delegates platform-specific resource operations to providers.

When you execute `terraform plan`, Core normally asks providers to read existing managed resources, evaluates the desired configuration, and calculates proposed changes. A plan is not a guarantee of successful deployment. Permissions, quotas, concurrent changes and service errors can still cause apply to fail.

## 4. What is a provider?

A provider is a plugin that gives Terraform knowledge of a platform or service. It defines supported resource types, data sources, configuration arguments and behavior.

| Provider source address | Platform |
|---|---|
| `hashicorp/aws` | Amazon Web Services |
| `hashicorp/azurerm` | Microsoft Azure resource management |
| `hashicorp/google` | Google Cloud |
| `hashicorp/kubernetes` | Kubernetes API |

These providers are examples, not requirements for this lab. We will install only the AWS provider.

The same Terraform workflow can be used across platforms, but the resource schemas, networking models, authentication and permissions differ. Knowing AWS Terraform does not automatically make you an Azure or GCP engineer.

## 5. Provider requirements versus provider configuration

### 5.1 versions.tf

```hcl
terraform {
  required_version = ">= 1.10.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
```

`required_version` constrains the Terraform CLI. We require at least 1.10 because the later S3 backend lab uses native S3 lockfiles.

`required_providers` declares the plugins this configuration needs. `aws` is the local provider name. `hashicorp/aws` identifies the provider's registry namespace and type. `~> 6.0` permits compatible 6.x releases but excludes 7.0 and later. This is an illustrative provider constraint for the lab; the instructor will validate the final package before deployment.

### 5.2 provider.tf

```hcl
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}
```

The provider block configures how the AWS provider operates. It is not a request to create an AWS resource. The region and tags come from variables, not from repeated hardcoded student edits.

### 5.3 terraform.tfvars

```hcl
aws_region   = "us-east-1"
project_name = "balerica"
environment  = "lab"
```

This is a partial example. The final file also contains the student's network configuration, personal AMI ID, key pair, allowed client CIDR and state bootstrap settings. Students edit only `terraform.tfvars`; the instructor supplies the remaining configuration and the bootstrap process generates backend settings.

## 6. Authentication is not authorization

Authentication answers: Who are you?

Authorization answers: What are you permitted to do?

The AWS provider can obtain credentials from supported AWS credential mechanisms, such as environment credentials, shared profiles or workload roles. Do not hardcode access keys or secret keys in HCL.

Before future deployment commands, verify your identity:

```bash
aws sts get-caller-identity
```

Check the account ID and ARN. Verify that the provider and backend use the intended account and region. An AWS CLI identity check alone is not proof that every provider or backend configuration uses the same credentials; explicit profiles or role assumptions can change that identity.

A valid login does not authorize every AWS operation. An AccessDenied error is not permission to attach AdministratorAccess, bypass company policy or delete state. Investigate and request approved permissions.

## 7. Resources: infrastructure Terraform manages

```hcl
resource "aws_vpc" "balerica" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "balerica-vpc"
  }
}
```

| Element | Meaning |
|---|---|
| `resource` | Declare a managed resource |
| `aws_vpc` | Resource type supplied by the AWS provider |
| `balerica` | Local resource name |
| `aws_vpc.balerica` | Terraform resource address |
| `cidr_block` | Resource argument |
| `aws_vpc.balerica.id` | Reference to the resulting AWS resource ID |

The local resource name is not the AWS VPC ID or the AWS Name tag. Changing the local name without a corresponding approved refactor can cause Terraform to propose replacement. A Name tag change is a different operation.

## 8. Data sources: information Terraform reads

A data source retrieves information rather than declaring ownership of a resource's lifecycle.

```hcl
data "aws_ami" "balerica" {
  owners = ["self"]

  filter {
    name   = "image-id"
    values = [var.balerica_ami_id]
  }

  filter {
    name   = "state"
    values = ["available"]
  }
}
```

The student will supply their own Balerica Bank AMI ID in `terraform.tfvars`. The provider looks for an available AMI owned by the authenticated account in the configured region.

The AMI must be compatible with the EC2 instance type and contain the installed application and a working startup service. Creating the AMI is Gate 04.

The data source does not create, modify or take ownership of that AMI. Destroying the application deployment will not deregister this separately created image or delete its backing snapshots.

## 9. Resource references and dependencies

```hcl
resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = "10.20.1.0/24"
  availability_zone       = "us-east-1a"
  map_public_ip_on_launch = true
}

resource "aws_instance" "balerica_bank" {
  ami                    = data.aws_ami.balerica.id
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public_a.id
  vpc_security_group_ids = [aws_security_group.balerica_app.id]
}
```

These are simplified excerpts; the security group, variables, routing and other required configuration are supplied in later gates. The final lab uses `for_each` to create nine subnets.

The subnet references the custom VPC. The instance references that subnet and a security group belonging to the same VPC. Terraform can infer dependencies from these references. It does not need you to paste the VPC or subnet ID into a configuration file.

**The Balerica Bank instance must not be deployed into the default VPC.**

```mermaid
flowchart TD
    V[Custom Balerica VPC] --> S[Public subnet A]
    V --> G[Application security group]
    V --> I[Internet Gateway]
    V --> R[Public route table]
    I --> D[Default internet route]
    R --> D
    R --> A[Route table association]
    S --> A
    S --> E[Balerica EC2]
    G --> E
    M[Personal AMI data source] --> E
```

Arrows represent prerequisite relationships, not packet flow. Independent operations may run in parallel. Terraform does not execute files alphabetically. A hidden dependency, such as requiring public routing before an application bootstrap needs internet access, may require an explicit `depends_on`. Use explicit dependencies only when references cannot express the relationship.

## 10. Unknown values and the execution plan

During an initial plan, a new VPC has no assigned AWS ID yet. Terraform may display:

```text
+ id = (known after apply)
```

This is normal. Terraform knows that an ID will be produced and can pass it to dependent resources after creation. It does not mean that the student should invent an ID or copy one from the default VPC.

For `for_each`, the instance keys must be known during planning. Our subnet keys will come from configured availability zones, not from IDs generated by AWS during apply.

## 11. The provider lifecycle

Providers generally implement operations that correspond to creating, reading, updating and deleting resources (CRUD). Not every resource supports every change in place.

| Operation | Example |
|---|---|
| Create | Create a VPC |
| Read | Retrieve its current attributes |
| Update | Modify a supported tag or setting |
| Delete | Remove a managed VPC after dependencies are removed |
| Replace | Recreate a resource when an attribute cannot be changed in place |

A provider can perform multiple API calls, polling and retries for one Terraform resource operation. The exact behavior depends on the provider and resource.

Terraform apply is not an atomic database transaction. A failure can leave some resources successfully created and others incomplete. Preserve state, investigate the error and review a fresh plan. Do not delete state and start over.

## 12. Provider installation and the dependency lock file

During Gate 03 and later initialization, you will encounter:

```bash
terraform init
```

This initializes the working directory, downloads required providers and modules, and initializes the configured backend. For the final lab, use the generated backend configuration:

```bash
terraform init -backend-config=backend.hcl
```

Do not run that final command until the S3 backend has been prepared in Gate 08.

Terraform records provider selections and checksums in `.terraform.lock.hcl`. Commit this file to the approved Git repository. It helps different engineers use consistent provider versions and verify downloaded packages.

| Item | Purpose |
|---|---|
| `versions.tf` | Version requirements |
| `.terraform.lock.hcl` | Selected provider versions and checksums |
| `.terraform/` | Local working data and downloaded plugins |
| `terraform init -upgrade` | Reconsider provider/module selections within allowed constraints |

The dependency lock file is not the state lock. Do not delete it to resolve an unexplained provider error. Provider upgrades are controlled changes: review release notes, test, inspect the lock-file diff and review the infrastructure plan.

The `.terraform/` directory is normally regenerable, but can contain backend metadata and sensitive information. Do not commit it or erase it casually during an incident.

## 13. Provider versus backend

```mermaid
flowchart LR
    T[Terraform Core] --> P[AWS provider]
    P --> A[AWS application resources]
    T <--> B[S3 backend]
    B <--> S[State object and lockfile]
```

| AWS provider | S3 backend |
|---|---|
| Manages AWS resources | Stores Terraform state |
| Uses provider configuration | Uses backend configuration |
| Can use normal input variables | Cannot reference normal input variables |
| Creates the Balerica VPC and EC2 | Maintains the state mapping and lock |

The state bucket will be bootstrapped separately in Gate 08. It will use versioning, encryption, public-access blocking and native S3 state locking. The bucket must exist before backend initialization and must survive application teardown.

The generated `backend.hcl` identifies the bucket, region and state key. It is not the state itself. The bootstrap will derive these settings from the student's single configuration file and AWS identity. Do not change the backend key to escape a state error: that can point Terraform at a different or empty state.

## 14. What happens during a Terraform execution?

1. `init` prepares the backend, modules and providers.
2. `validate` checks configuration structure and consistency.
3. `plan` evaluates configuration, reads relevant infrastructure and compares desired and observed state using the managed resource mappings.
4. The engineer reviews the proposed additions, changes, replacements and deletions.
5. `apply` executes approved operations through providers in dependency order.
6. Terraform records resulting managed resource information in state.
7. The engineer verifies application behavior and reviews a subsequent plan.

A successful apply is not proof that FastAPI is running or that the banking application processes transactions. Application validation remains mandatory.

## 15. Command preview

| Command | Purpose |
|---|---|
| `terraform version` | Display CLI version |
| `terraform init` | Initialize the working directory |
| `terraform providers` | Inspect provider requirements |
| `terraform fmt -check` | Check formatting |
| `terraform validate` | Check configuration consistency |
| `terraform graph` | Generate a dependency graph in DOT format |
| `terraform plan` | Preview infrastructure changes |
| `terraform state list` | List managed resource addresses |
| `terraform output` | Display root-module outputs |
| `terraform apply` | Execute reviewed changes |
| `terraform destroy` | Remove managed infrastructure after review |

These are conceptual examples. Some commands require an initialized configuration, credentials or existing state. Do not run infrastructure-changing commands during Gate 02.

## 16. The Sith warning: three different locks and controls

- `.terraform.lock.hcl`: provider dependency selections and checksums.
- S3 `terraform.tfstate.tflock`: coordination of state-writing operations.
- IAM and organizational change control: authorization to perform operations.

Do not confuse them. Deleting a dependency lock file does not release a state lock. Deleting a state lock does not grant permission to deploy. Deleting state does not delete AWS infrastructure.

**Unauthorized deletion or manipulation of authoritative state or configuration is a critical infrastructure incident. In this program it is a serious professional conduct failure; at work it can lead to immediate termination under applicable employer policy.**

If an AI assistant recommends deleting state to fix an error, stop and escalate. You are responsible for the commands you execute. Preserve authoritative HCL, the provider lock file and recoverable environment configuration. Use approved source control and protected remote state.

Chewbacca is watching. Ignorance is not a change management procedure.

## 17. Student exercises

Create `gate02_answers.md`. Answer in your own words. No AWS deployment is required.

1. Explain why Terraform Core does not need to implement every AWS API itself.
2. Identify the provider source, local name and version constraint in `versions.tf`.
3. Explain the difference between `required_providers` and `provider "aws"`.
4. Explain why valid AWS credentials do not guarantee permission to create a VPC.
5. Identify the resource type, local name, address and AWS ID reference in the VPC example.
6. Explain why the personal AMI is a data source rather than a managed resource in this lab.
7. Draw the dependency relationships between the custom VPC, public subnet, security group, AMI and EC2 instance.
8. Explain why `(known after apply)` is normal for a newly created VPC ID.
9. Explain the difference between the AWS provider and S3 backend.
10. Compare `.terraform.lock.hcl` with the S3 state lockfile.
11. An apply creates six subnets and then fails. What should you do? What must you never do?
12. A student deletes the VPC resource block and proposes applying immediately. Explain the possible consequences and the correct response.

## 18. Instructor answer key

1. Providers implement platform-specific schemas and operations; Core coordinates them.
2. `hashicorp/aws`, `aws`, `~> 6.0` (6.x).
3. Requirements select the plugin and compatible versions; configuration supplies runtime settings such as region.
4. Authentication establishes identity; IAM and other policy controls determine allowed operations.
5. `aws_vpc`, `balerica`, `aws_vpc.balerica`, `aws_vpc.balerica.id`.
6. The AMI already exists and is read for deployment. Its lifecycle remains separate.
7. VPC precedes subnet and security group; subnet, security group and AMI lookup precede EC2. Routing prerequisites must also be addressed for application connectivity.
8. AWS assigns the ID during creation; Terraform resolves dependent references afterward.
9. Provider manages application resources; backend stores state and supports locking. Their configurations are separate.
10. Dependency lock records provider selections/checksums; state lock coordinates operations on shared state.
11. Stop, preserve state, inspect the error and actual resources, verify identity and permissions, escalate as required, then review an approved fresh plan. Never delete state or bypass locks to start over.
12. Missing configuration may produce validation errors or a plan to destroy tracked resources. Restore or review the intended configuration through Git and approved change control before applying anything.

## 19. Gate completion criteria

- [ ] Explain Core, providers and backends without confusing their responsibilities.
- [ ] Explain resource versus data source.
- [ ] Identify Terraform addresses and dependency references.
- [ ] Explain how the personal AMI enters the custom VPC.
- [ ] Distinguish provider dependency locking from state locking.
- [ ] Explain why apply can partially succeed.
- [ ] Submit `gate02_answers.md` to the approved student repository.
- [ ] Confirm that no infrastructure was deployed or destroyed in this gate.

## 20. Official reading material

- [Terraform providers](https://developer.hashicorp.com/terraform/language/providers)
- [Provider requirements](https://developer.hashicorp.com/terraform/language/providers/requirements)
- [Dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
- [Resource references](https://developer.hashicorp.com/terraform/language/expressions/references)
- [Data sources](https://developer.hashicorp.com/terraform/language/data-sources)
- [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)

**Next: Gate 03 — Terraform Installation and AWS Authentication.**
