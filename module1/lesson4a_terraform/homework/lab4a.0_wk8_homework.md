# SEIR Foundations — Module 1, Lesson 4A Homework

## Catch Up, Then Terraform It

**Course:** SEIR Foundations  
**Lesson:** Module 1 / Lesson 4A — Terraform Foundations (Week 8)  
**Difficulty:** Beginner  
**Format:** Individual homework (finish all of Week 7, then get Terraform working) + *now mandatory* "Be A Man" extra credit  
**Homework deadline:** **Tuesday, December 8, 2026, at 12:00 PM Eastern Time** (11:00 AM Central / 9:00 AM Pacific / 5:00 PM London)  
**Submission methods:** Send to Theo via FB DM or email  
**Class lab:** [tf_demo / class5](https://github.com/BalericaAI/tf_demo/tree/main/class5) — files [`0-Auth.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/0-Auth.tf) and [`1-VPC.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/1-VPC.tf) only  
**Week 7 homework:** [VPC: Draw the Map Before You Build the City](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md)

> **Chewbacca's message:** RRRRAAAWWWRRR! This week has two jobs: finish everything from Week 7 — every last BAM — and prove your machine can build AWS with Terraform. Unfinished work helps nobody. Finished-late work still counts.

---

## 1. Purpose

This week, the class lab is your **first Terraform build**. Using two files from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5) — `0-Auth.tf` (the AWS provider) and `1-VPC.tf` (one VPC) — you deploy real AWS resources from code instead of clicks. A successful lab means **Terraform created a VPC in your own AWS account.**

This week is also a **catch-up week**. Week 7 was big, so this week you finish **all** of it, including every **Be A Man** item.

This week you will:

- **Finish** every part of the Week 7 homework, including **BAM_7.1 through BAM_7.7** — they are **required** this week, not extra credit.
- **Run** the Terraform prerequisite check script, and fix your machine until every check passes.
- **Rebuild** the class Terraform lab — `0-Auth.tf` and `1-VPC.tf` only — and prove Terraform deployed a VPC in your AWS account.
- **Explain** what Terraform did, in your own words.
- **(Optional)** Build, check, and **destroy** a Terraform VPC of your own.

**Why this matters:** next class continues this exact Terraform project. If your machine can't run `terraform apply` today, you can't follow along next time. And on a real team, a half-finished ticket is worth less than a late finished one.

**There are no automatic failure conditions this week.** Read the requirements carefully anyway.

 

> ⚠️⚠️⚠️ **WARNING: ALL HOMEWORK MUST BE SUBMITTED — BETTER LATE THAN NEVER** ⚠️⚠️⚠️
>
> 🚨 Missing work can't be graded. **Late work still counts.** If any part of Week 7 — or any week before it — is unfinished, finish it and turn it in. 🚨
>
> 📅 Everything for this week is due **Tuesday, December 8, 2026, at 12:00 PM Eastern Time**. Already past a deadline? Submit **anyway**, as soon as it's done.

 

---

## 2. The big picture

You aren't learning Terraform to pass a homework check. Companies pay DevOps engineers to turn infrastructure into **code that a team can review, repeat, and recover**. This week is step one, and it's worth more than it looks.

### 2.1 What this week is worth to a company

| What you did this week | What the company gets | How it sounds in an interview |
|------------------------|-----------------------|-------------------------------|
| Made your machine pass the prerequisite check | A **known-good toolchain** — no "it works on my machine," and no half a day lost to setup on a new engineer's first day | "I check my tooling and credentials before I touch infrastructure." |
| Built a VPC from `.tf` files instead of clicks | The **same network every time**, from code anyone on the team can read and review | "Our network is defined in code, so it's rebuilt the same way every time." |
| Read `terraform plan` before typing `yes` | **Fewer outages** — every change is visible before it happens | "Nothing reaches AWS without me reading the plan first." |
| Kept state out of your public repo | **No leaked account data**, and one source of truth for what Terraform manages | "State never goes in Git. It's sensitive, and it's the map of what we own." |
| Finished every outstanding Week 7 item | A **reliable teammate**. Unfinished tickets block other people; late-but-done work unblocks them | "When I own a ticket, it gets finished." |

### 2.2 Talk about it like a 99th-percentile engineer

❌ "I installed Terraform and made a VPC."

✅ "I set up and verified a Terraform toolchain against my AWS account, then built a VPC from code in `eu-west-1`. I reviewed the plan before applying, confirmed the result in both `terraform state` and the console, and kept the state file out of version control. Next I'd move that state to a remote backend, so a team could work on it safely."

That answer shows **verification** (checked the toolchain and the result twice), **safety** (read the plan, protected state), and **what comes next** (remote state — next class).

### 2.3 Where this goes at work

1. An engineer's machine (or a pipeline runner) has a verified Terraform and AWS toolchain. ← **you are here**
2. The infrastructure is written as `.tf` files in a Git repo. ← **you are here**
3. A pull request shows `terraform plan`, and a teammate reviews it.
4. A pipeline runs `terraform apply`, using **remote state** shared by the team. ← **next class**

### 2.4 Watch

| Watch | Length | Why |
|-------|--------|-----|
| TechWorld with Nana — [If I would start DevOps from 0: How would I start and what would I learn](https://youtu.be/Cpy20DnIDTI) | under 30 min | Where **infrastructure as code** sits on the road to a DevOps job, and what comes after it |

**Think about:** a new engineer joins your team tomorrow. Which is faster for them — reading `1-VPC.tf`, or clicking through the console to figure out how the VPC was built?

---

## 3. Folder structure (required)

Same repo and format as previous weeks — see [Aaron's example HW Repo](https://github.com/aaron-dm-mcdonald/seir-foundations-homework). Your `lesson4_vpc/` folder must now be **complete**, BAM files included, and you add a new `lesson4a_terraform/` folder.

```
seir-foundations-homework/
└── module1/
    ├── lab0_basics/
    ├── lab0.5_basics_contd/
    ├── lesson1_ec2/
    ├── lesson2_slack/
    ├── lesson3_jira/
    ├── lesson4_vpc/                                 (Week 7 — every file, now including all BAMs)
    │   ├── README.md
    │   ├── network_architecture_YourNameHere.txt
    │   ├── subnetting_practice_YourNameHere.txt
    │   ├── lesson4_notes.md                         (with its BAM section)
    │   └── screenshots/
    │       ├── Maarek_Section27_quiz.jpg
    │       ├── public_subnet_a.jpg
    │       ├── public_subnet_b.jpg
    │       ├── public_subnet_c.jpg
    │       ├── binary_game_high_score.jpg
    │       ├── BAM_7.1.jpg
    │       ├── BAM_7.2a.jpg
    │       ├── BAM_7.2b.jpg
    │       ├── BAM_7.3a.jpg
    │       ├── BAM_7.3b.jpg
    │       ├── BAM_7.4.jpg
    │       ├── BAM_7.5.jpg
    │       ├── BAM_7.6.jpg
    │       └── BAM_7.7.jpg
    └── lesson4a_terraform/                          (Week 8 — new)
        ├── README.md                                (your evidence tables — Section 7)
        ├── lesson4a_notes.md                        (Section 6.5, plus a BAM section if you do extra credit)
        └── screenshots/
            ├── tf_prereq_check.jpg
            ├── tf_apply.jpg
            ├── tf_vpc_console.jpg
            └── BAM_8.1.jpg                          (extra credit)
```

Use these file names exactly — they are how your work gets checked.

> 🔒 Your homework repo gets **screenshots, your README, and your notes only**. **Never** copy `terraform.tfstate`, `terraform.tfstate.backup`, the `.terraform/` folder, or any `.tfvars` file into it. State files can hold account details, and your homework repo is public.

---

## 4. Required — Finish ALL of Week 7, including every BAM

The [Week 7 homework](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md) is part of this week's work. Its **required** sections and its **Be A Man** items (**BAM_7.1–7.7**) are **all required now**. Follow the Week 7 posting for the steps and screenshot rules — they haven't changed — with these updates:

| Item | Week 7 section | What's different this week |
|------|----------------|----------------------------|
| Reading, videos, Maarek Section 27 quiz | 3 | Nothing — finish it if you haven't |
| Network design | 4 | Nothing — your VPC is still `10.1<birth-year digits>.0.0/16` |
| Class EC2 lab in your VPC | 5 | Nothing — three `public_subnet_*.jpg` screenshots on port 80 |
| Cisco Binary Game | 6 | Nothing |
| Subnetting practice (20 questions) | 7 | Nothing — show your work |
| **BAM_7.1** — check your math with Python | 10 | **Required** |
| **BAM_7.2** — Jira backlog | 10 | **Required** |
| **BAM_7.3** — change request, classmate review | 10 | **Required.** Find a reviewer now — this one needs another person |
| **BAM_7.4** — private tiers + Resource map | 10 | **Required** |
| **BAM_7.5** — teardown ticket | 10 | **Required.** Set the ticket's due date to **December 8, 2026** |
| **BAM_7.6** — Jira backlog with Python | 10 | **Required** |
| **BAM_7.7** — VPC runbook Steps 0–3 | 10 | **Required.** Still Steps 0–3 only |

Use the Week 7 **Definition of done** (Section 11) as your checklist. Every box — required **and** extra credit — must be checked.

✅ Week 7's `README.md` lists every item with a file, and every file exists in `screenshots/`.  
❌ "I'll do the BAMs later." This week, they **are** the homework.

---

## 5. Required — Terraform prerequisite check

**Submission:** `tf_prereq_check.jpg`

Before Terraform can build anything, your machine needs four things: the **AWS CLI** (installed, configured, and signed in), the **Terraform** binary, the **TheoWAF** folder, and a Terraform **`.gitignore`**. A script from the [class 5 README](https://github.com/BalericaAI/tf_demo/blob/main/class5/README.md) checks all of them.

> 🔒 **Read before you run.** The command below downloads a script and runs it. That's normal in class, but a professional always reads a script first. Open [`check.sh`](https://github.com/aaron-dm-mcdonald/class8-notes/blob/main/terraform/terraform-basics/assets/check.sh) in your browser and skim what it does before you run it.

**Windows users:** run **Git Bash as an administrator**.

```bash
whoami && date
curl https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

If you get a **revocation error**, run this instead:

```bash
curl --ssl-no-revoke https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

📖 **Docs:** [Install Terraform](https://developer.hashicorp.com/terraform/install) · [AWS provider — authentication and configuration](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)

### 5.1 If a check fails

Don't guess and don't skip it. Go back to the **class 8 install document** and work through it until your machine is configured correctly, then run the script again.

**Don't have the class 8 install document?** Reach out to the **class admins** and ask for it. That's what they're there for.

| The script says | Where to look |
|-----------------|---------------|
| `ERROR: 'aws --version' failed` | Class 8 install document — install the AWS CLI |
| `ERROR: 'aws configure list' shows required settings are not set` | Run `aws configure` as the install document shows |
| `ERROR: 'aws sts get-caller-identity' failed` | Your AWS credentials are wrong or expired — install document, `aws configure` section |
| `ERROR: 'terraform --version' failed` | Class 8 install document — install Terraform (Chocolatey on Windows, Homebrew on Mac) |

### 5.2 What the screenshot must show

1. The output of `whoami && date`
2. **Every** section of the script passing: `AWS CLI is installed`, `AWS CLI is configured`, `AWS authentication successful`, `Terraform is installed` with its version, the **TheoWAF** directory, and `Successfully downloaded .gitignore`
3. Your **computer's clock with the date**

> 🔒 The script prints your `aws sts get-caller-identity` result. **Blur your 12-digit AWS account number** and the ARN before you upload the screenshot.

---

## 6. Required — Rebuild the class Terraform lab (files 0 and 1 only)

**Submissions:** `tf_apply.jpg`, `tf_vpc_console.jpg`, the **Section 6.4** evidence table, and the **Section 6.5** notes

A successful lab means **Terraform deployed a resource in your own AWS account.** You build exactly what class built — no more:

| File | What it does |
|------|--------------|
| [`0-Auth.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/0-Auth.tf) | Tells Terraform to use the **AWS provider** (version `~> 3.0`) in **`eu-west-1`** (Ireland) |
| [`1-VPC.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/1-VPC.tf) | Creates **one VPC**, `aws_vpc.app1`, with CIDR **`10.32.0.0/16`** and tags `Name = app1`, `Service = application1`, `Owner = Chewbacca`, `Planet = Mustafar` |

📖 **Docs:** [AWS provider overview](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) (what `0-Auth.tf` configures) · [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) (what `1-VPC.tf` builds)

> ⚠️ **Version note:** `0-Auth.tf` pins the AWS provider to **`~> 3.0`**, but the registry opens on the **latest** version. Use the registry's **version dropdown** to read the docs for the version `terraform init` installed.

### 6.1 Set up the folder — only two files

Terraform reads **every** `.tf` file in the folder it runs in. The `class5` repo folder holds many later files (subnets, NAT, load balancer…), so copying the whole folder would make Terraform try to build all of them.

1. Make a `class5` folder inside your TheoWAF Terraform folder (the prerequisite script created `~/Documents/TheoWAF/class8/SEIR_Foundations/AWS/Terraform`).
2. Put **only** `0-Auth.tf` and `1-VPC.tf` in it. Copy them exactly as they are in the repo.
3. **Do not** copy `A-backend.tf`. It points at an S3 bucket (`mylocalterraform`) that isn't yours, and this week's state stays **local**.

✅ `ls` in your `class5` folder shows `0-Auth.tf` and `1-VPC.tf` (plus Terraform's own files after `init`).  
❌ `ls` shows `2-Subnets.tf`, `3-IGW.tf`, `A-backend.tf`, or anything else.

### 6.2 Run the build

📖 **Docs:** [`terraform init`](https://developer.hashicorp.com/terraform/cli/commands/init) · [`terraform fmt`](https://developer.hashicorp.com/terraform/cli/commands/fmt) · [`terraform validate`](https://developer.hashicorp.com/terraform/cli/commands/validate) · [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) · [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) · [`terraform state list`](https://developer.hashicorp.com/terraform/cli/commands/state/list) · [`terraform state show`](https://developer.hashicorp.com/terraform/cli/commands/state/show)

From inside your `class5` folder:

```bash
whoami && date
terraform version
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform state list
terraform state show aws_vpc.app1
```

- **`terraform plan`** must say **`Plan: 1 to add, 0 to change, 0 to destroy.`** If it says more than 1 to add, you have extra `.tf` files in the folder — **stop** and go back to 5.1.
- **`terraform apply`** shows the plan again and asks for confirmation. **Read it**, then type `yes`. Never type `yes` to a plan you haven't read.
- If you already built this VPC in class and the folder still has its state, `plan` says **`No changes.`** That's a pass too — your machine still works and Terraform still knows your VPC.

> ⚠️ **Do not run `terraform destroy` on this folder, and do not delete `terraform.tfstate`.** Next class continues this exact VPC and state. An empty VPC has **no hourly charge**.

### 6.3 What the screenshots must show

| Screenshot | It must show |
|------------|--------------|
| `tf_apply.jpg` | `whoami && date`; the result of `terraform apply` — either **`Apply complete! Resources: 1 added, 0 changed, 0 destroyed.`** or **`No changes.`**; `terraform state list` showing **only** `aws_vpc.app1`; and `terraform state show aws_vpc.app1` with the VPC **`id`** and **`cidr_block = "10.32.0.0/16"`**. Your computer's clock must be visible |
| `tf_vpc_console.jpg` | The AWS console in **Europe (Ireland) `eu-west-1`** → **VPC → Your VPCs → `app1`**, with its **VPC ID**, **IPv4 CIDR `10.32.0.0/16`**, and its **Tags** tab (`Owner = Chewbacca`, `Planet = Mustafar`). Your computer's clock must be visible |

Long output? Use two terminal windows or scroll — but every item above must be readable in `tf_apply.jpg`.

| Rule | Result |
|------|--------|
| The VPC ID in `tf_apply.jpg` doesn't match the VPC ID in `tf_vpc_console.jpg` | Those screenshots do not count |
| The console screenshot isn't in **`eu-west-1`**, or the VPC isn't `10.32.0.0/16` | That screenshot does not count |
| `terraform state list` shows more than `aws_vpc.app1` | Partial credit at most — you built more than the lab |
| The VPC was created by clicking in the console, not by Terraform | No credit for Section 6 |

### 6.4 Evidence table (put this in your `lesson4a_terraform/README.md`)

| Date (local) | Time zone | Region | VPC ID | CIDR | Terraform version | AWS provider version | `apply` result | Screenshots |
|--------------|-----------|--------|--------|------|-------------------|----------------------|----------------|-------------|
| 2026-12-05 | America/Chicago | eu-west-1 | vpc-0abc123example | 10.32.0.0/16 | 1.x.x | 3.x.x | Apply complete! Resources: 1 added | `screenshots/tf_apply.jpg`, `screenshots/tf_vpc_console.jpg` |

(The row is an example — replace it with your real values. Your **Terraform version** comes from `terraform version`. Your **AWS provider version** is the one `terraform init` printed when it installed `hashicorp/aws`. It's also in the `.terraform.lock.hcl` file.)

### 6.5 Notes — `lesson4a_notes.md`

Start the file with a section called **What Terraform did**. In **at least 5 sentences**, in your own words, explain:

- What `terraform init` downloaded, and why it needed to.
- What `terraform plan` told you would happen, **before** anything changed in AWS.
- What `aws_vpc.app1` means — the **type**, the **name**, and how Terraform uses them.
- Where your **state** lives right now, and why you must not delete it.
- Anything that went wrong — in the prerequisite check or the build — and how you fixed it.

Then add two short lists: **Mistakes I made** and **Commands I now know by heart**.

> 🏛️ **Well-Architected check:** you just created infrastructure from **code**, not clicks. That's the AWS Well-Architected **Reliability** best practice [REL07-BP01 — Use automation when obtaining or scaling resources](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_adapt_to_changes_autoscale_adapt.html), whose desired outcome is managing infrastructure as code, kept in version control. Reading the plan **before** typing `yes` is the habit behind [REL08-BP05 — Deploy changes with automation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_tracking_change_management_automated_changemgmt.html). See Topic 3 in the Deep dive.

---

## 7. Evidence table (put this in your `lesson4a_terraform/README.md`)

| Item | File | Done? |
|------|------|-------|
| Week 7 — everything, including BAM_7.1–7.7 | `../lesson4_vpc/` (every file in Section 3) | Yes / No |
| Terraform prerequisite check — every check passing | `screenshots/tf_prereq_check.jpg` | Yes / No |
| Terraform build — apply, state list, state show | `screenshots/tf_apply.jpg` | Yes / No |
| VPC `app1` in the console, `eu-west-1` | `screenshots/tf_vpc_console.jpg` | Yes / No |
| Terraform build evidence table (Section 6.4) | in this README | Yes / No |
| Notes: What Terraform did | `lesson4a_notes.md` | Yes / No |

Under the table, add:

- **Week 7 items I finished this week** (list them — be honest; late is fine, missing is not):
- **Did the prerequisite script pass on the first try? If not, what did you fix?**
- **My VPC ID from Terraform:**

---

## 8. Deep dive (no submission)

Nothing to turn in for this section. **BAM work assumes you've watched or read at least half of the deep-dive content.** These are for students who want to go further — and for anyone who wants next class to feel easy.

### Topic 1 — What Terraform is and how it works

| Read | Watch |
|------|-------|
| [HashiCorp: What is Terraform?](https://developer.hashicorp.com/terraform/intro) | The whiteboard video on the same page — HashiCorp co-founder **Armon Dadgar** explains Terraform |
| [Terraform Registry: `aws_vpc` resource](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) | |
| [Terraform developer docs — home](https://developer.hashicorp.com/terraform) and [AWS provider docs — home](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) | |
| [State](https://developer.hashicorp.com/terraform/language/state) — what `terraform.tfstate` is for | |

**Lab hook:** open the `aws_vpc` page and find `cidr_block` and `tags` — the two arguments in `1-VPC.tf`. Which other arguments could you add? (`enable_dns_hostnames` should look familiar from Week 7.)

**Think about:** Terraform's core workflow is **write → plan → apply**. Which of those three steps changed nothing in AWS?

### Topic 2 — Preview: Lab 4A, Gates 01–03

The course repo has a full Terraform lab, [Special Lab 4A: Terraform Foundations](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/readme.md). Its first three gates are reading only — **no AWS resources** — and cover exactly what you did this week:

| Read | What it covers |
|------|----------------|
| [Gate 01 — Declarative versus Imperative Programming](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/gate01.md) | Why Terraform ("what I want") feels so different from Week 7's Bash script ("do these steps") |
| [Gate 02 — Terraform Architecture and Providers](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/gate02.md) | What a **provider** is — the `hashicorp/aws` block in `0-Auth.tf` |
| [Gate 03 — Terraform Installation and AWS Authentication](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/gate03.md) | How Terraform finds your AWS credentials — what the prerequisite script checked |

**Think about:** in Week 7 you built a VPC with clicks, and the class built one with a Bash script. This week you built one with Terraform. If you had to build the **same** VPC 50 times, which would you pick, and why?

### Topic 3 — The AWS Well-Architected Framework: infrastructure as code

The **Well-Architected Framework** is AWS's official set of best practices, organized into six pillars ([overview](https://aws.amazon.com/architecture/well-architected/), [the six pillars](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)). Three of its best practices describe exactly what Terraform gives you:

| Read | Pillar | What it says | Where you did it this week |
|------|--------|--------------|----------------------------|
| [REL07-BP01 — Use automation when obtaining or scaling resources](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_adapt_to_changes_autoscale_adapt.html) | Reliability | Manage your infrastructure **as code**, kept in **version control** | Section 6 — your VPC came from `1-VPC.tf`, not clicks |
| [REL08-BP05 — Deploy changes with automation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_tracking_change_management_automated_changemgmt.html) | Reliability | Automate deployments so human error can't creep in; **manual changes** are an anti-pattern | Section 6 — `plan`, then `apply`, the same way every time |
| [OPS05-BP01 — Use version control](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops_dev_integ_version_control.html) | Operational excellence | Track every change, so you can always go back to a known good version | The `tf_demo` repo itself — every `.tf` file is in Git |

**Think about:** REL08-BP05 lists "manual changes" as an anti-pattern. If you changed the `app1` VPC's tags by **clicking** in the console, what would `terraform plan` say next time?

---

## 9. "Be A Man" (BAM) extra credit

Everything in this section is optional, and it assumes you've watched or read at least half of the deep dive (Section 8). (Remember: **BAM_7.1–7.7 are not optional this week** — they're in Section 4.)

**Every BAM screenshot must prove its time:** terminal screenshots show `whoami && date`, and every screenshot shows your **computer's clock with the date**. Add a **BAM** section to `lesson4a_notes.md`.

> 🔒 **Never show** your AWS access keys, secret keys, session tokens, your `~/.aws/credentials` file, or your AWS account number (blur it) in any screenshot, README, GitHub commit, or AI prompt.

### BAM_8.1 — Your own Terraform VPC: build it, check it, destroy it

**Submission:** `BAM_8.1.jpg`

In Section 6 you're told **never** to destroy the class VPC. Here you practice `terraform destroy` **safely** — on a VPC of your own, in a **separate folder**, with its **own** state file. Destroying here can never touch the class VPC.

📖 **Docs:** [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) · [AWS provider — `default_tags`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) · [Input variables](https://developer.hashicorp.com/terraform/language/values/variables) · [`terraform destroy`](https://developer.hashicorp.com/terraform/cli/commands/destroy)

1. Make a new folder **next to** `class5`, called `bam8_mine` (inside your TheoWAF Terraform folder). **Not** inside `class5`.
2. Create these two files in it. Change the two values marked `<--`.

`0-Auth.tf`:

```hcl
# 0-Auth.tf — BAM_8.1: provider setup for YOUR practice VPC.
# This folder is separate from class5/, so Terraform keeps a separate
# state file here. A destroy in this folder can never touch the class VPC.

variable "aws_region" {
  description = "AWS region for the practice VPC. Same region as class: Ireland."
  type        = string
  default     = "eu-west-1"
}

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 3.0" # same provider family as the class files
    }
  }
}

provider "aws" {
  region = var.aws_region

  # Every resource this provider creates gets these tags automatically.
  # Owner = Chewbacca is the class standard.
  default_tags {
    tags = {
      Owner   = "Chewbacca"
      Project = "seir-bam-8-1"
    }
  }
}
```

`1-VPC.tf`:

```hcl
# 1-VPC.tf — BAM_8.1: one empty VPC, using YOUR Week 7 CIDR.
# COST: an empty VPC has no hourly charge. You still destroy it at the end.

resource "aws_vpc" "mine" {
  # Same rule as Week 7: 10.1<last two digits of your birth year>.0.0/16
  cidr_block = "10.184.0.0/16" # <-- replace 184 with YOUR number

  tags = {
    Name = "bam8-YourNameHere" # <-- your name
  }
}
```

3. From inside `bam8_mine`, run:

```bash
whoami && date
terraform init
terraform plan
terraform apply
terraform state show aws_vpc.mine
terraform destroy
terraform state list
```

- `plan` must say **`Plan: 1 to add`**. `apply` builds your VPC.
- **Before you run `destroy`, check you're in `bam8_mine`** (`pwd`). `destroy` shows its own plan — it must say **`Plan: 0 to add, 0 to change, 1 to destroy`** and name `aws_vpc.mine`. If it names `aws_vpc.app1`, you're in the wrong folder: type `no`.
- The final `terraform state list` should print **nothing**.

Your screenshot must show `whoami && date`, the `state show` output with **your** CIDR and the **`Owner = Chewbacca`** tag, **`Destroy complete! Resources: 1 destroyed.`**, the empty `state list`, and your computer's clock.

In `lesson4a_notes.md`, under **BAM**, record:

- Your practice VPC's ID and CIDR.
- Your `Owner` tag came from `default_tags`, not from `1-VPC.tf`. Where does Terraform show that?
- In 2–3 sentences: why does keeping this in a **separate folder** keep the class VPC safe?

> ✅ After this BAM, **VPC → Your VPCs** in `eu-west-1` shows `app1` (the class VPC) and **no** `bam8-…` VPC.

### Extra credit evidence table

| Item | Requirement | Screenshot | Done? |
|------|-------------|------------|-------|
| BAM_8.1 | Your own VPC built, checked, and destroyed with Terraform, in a separate folder | `screenshots/BAM_8.1.jpg` | Yes / No |

**Screenshot guidance:** Do not expose private keys, passwords, AWS access keys, secret keys, session tokens, your AWS account number, or other secrets in any screenshot.

---

## 10. Definition of done

 

> ⚠️⚠️⚠️ **WARNING: ALL HOMEWORK MUST BE SUBMITTED — BETTER LATE THAN NEVER** ⚠️⚠️⚠️
>
> 🚨 Missing work can't be graded. **Late work still counts.** Finish every Week 7 item — including BAM_7.1–7.7 — and turn it in. 🚨
>
> 📅 Everything is due **Tuesday, December 8, 2026, at 12:00 PM Eastern Time**. Past a deadline? Submit **anyway**.

 

**Required**
- [ ] Every box in the **Week 7 Definition of done** is checked — required items **and** BAM_7.1–7.7.
- [ ] My BAM_7.5 teardown ticket's due date is **December 8, 2026**.
- [ ] I ran the Terraform prerequisite script, fixed my machine using the **class 8 install document** (or asked the admins for it), and uploaded `tf_prereq_check.jpg` with **every check passing** and my account number blurred.
- [ ] My `class5` folder holds **only** `0-Auth.tf` and `1-VPC.tf` (no `A-backend.tf`, no later files).
- [ ] `terraform plan` showed **1 to add** (or **No changes** if I built it in class), and I **read the plan** before typing `yes`.
- [ ] I uploaded `tf_apply.jpg` (apply result, `state list` with only `aws_vpc.app1`, and `state show` with the VPC ID and `10.32.0.0/16`) and `tf_vpc_console.jpg` (`app1` in `eu-west-1` with its tags). The VPC IDs match.
- [ ] I did **not** destroy the class VPC or delete its state file.
- [ ] My `lesson4a_terraform/README.md` has both evidence tables, with every line under them filled in.
- [ ] `lesson4a_notes.md` explains **What Terraform did** in at least 5 sentences, plus **Mistakes I made** and **Commands I now know by heart**.
- [ ] No `terraform.tfstate`, `.terraform/`, or `.tfvars` file is in my homework repo.
- [ ] I committed and pushed everything to my GitHub repository by **Tuesday, December 8, 2026, 12:00 PM Eastern Time**.

**Extra credit**
- [ ] `BAM_8.1.jpg` — my own VPC built, checked, and **destroyed** with Terraform in `bam8_mine`; `state list` is empty, and only `app1` remains in the console.
- [ ] No secrets or account numbers appear in any screenshot or commit.

> **Chewbacca's final assessment:** RRRRAAAWWWRRR! You closed out Week 7 — every BAM — and your machine now turns code into AWS. That's the whole game: write it, plan it, read the plan, apply it. Next class, the same Terraform project grows subnets and an Internet Gateway, and you'll already know the drill.
