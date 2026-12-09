# SEIR Foundations — Module 1, Lesson 4A Homework

## Build It, Check It, Destroy It

**Course:** SEIR Foundations  
**Lesson:** Module 1 / Lesson 4A — Terraform Foundations (Week 9)  
**Difficulty:** Beginner  
**Format:** Individual homework (finish all of Weeks 7 and 8, then build, check, and destroy your own Terraform VPC) + *now mandatory* "Be A Man" extra credit (BAM_7.1–7.7, BAM_8.1) + optional Week 9 extra credit (BAM_9.1–9.7)  
**Homework deadline:** **Tuesday, December 22, 2026, at 12:00 PM Eastern Time** (11:00 AM Central / 9:00 AM Pacific / 5:00 PM London)  
**Submission methods:** Send to Theo via FB DM or email  
**Reference courses:** Udemy — [HashiCorp Certified Terraform Associate 004 Exam Prep Course](https://www.udemy.com/course/hashicorp-certified-terraform-associate-004/) and [Terraform on AWS with SRE & IaC DevOps | Real-World 22 Demos](https://www.udemy.com/course/terraform-on-aws-with-sre-iac-devops-real-world-demos/), plus Stéphane Maarek's AWS Certified Solutions Architect – Associate  
**Class lab:** [tf_demo / class5](https://github.com/BalericaAI/tf_demo/tree/main/class5) — files `0-Auth.tf` through `5-Route.tf`, plus [`A-backend.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/lesson_files/A-backend.tf) and [`outputs.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/lesson_files/outputs.tf) from [`class5_tonight/lesson_files`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/lesson_files)  
**Class runbook:** [Class 5: Output, S3 Backend, Six Subnets, Internet Gateway](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/Runbook.md)  
**Week 7 homework:** [VPC: Draw the Map Before You Build the City](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md)  
**Week 8 homework:** [Catch Up, Then Terraform It](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk8_homework.md)

> **Chewbacca's message:** RRRRAAAWWWRRR! Anyone can build. An engineer can build, check, **and** tear down — on purpose, without touching anything else. This week you finish Weeks 7 and 8, grow the class network to a full VPC with remote state, and prove you can tear it all down on purpose.

---

## 1. Purpose

In class this week, the **class 5 Terraform project** from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5) grows from one VPC into a full network. Terraform's **state** moves into an **S3 backend**, an **outputs** file prints the IDs Terraform knows, and files **2–5** add **six subnets**, an **Internet Gateway**, a **NAT gateway**, and **route tables**. Your homework does seven things:

1. **Reads and watches** — two Udemy Terraform courses, plus **Maarek SAA Sections 12 (Amazon S3 Introduction) and 13 (Advanced Amazon S3)** and their quizzes.
2. **Finishes Week 7** — every required section and every **Be A Man** item (**BAM_7.1–7.7**).
3. **Finishes Week 8** — the Terraform prerequisite check and the class 5 build (`0-Auth.tf` and `1-VPC.tf`), with the same screenshots.
4. **Completes the class 5 lab** — remote state, outputs, subnets, IGW, NAT, and routes — and then **destroys** the network with a reviewed plan.
5. **Builds, checks, and destroys a Terraform VPC of your own** (**BAM_8.1**) — **mandatory** this week.
6. **Deploys the class lab 21 times**, destroying it after every run.
7. **Answers 12 Terraform interview questions** — together with your spotter and teammates.

Already finished a Week 7 or Week 8 item? It counts — just make sure it's pushed to your repo. Not finished? This is the week.

This week you will:

- **Finish** every part of Week 7, including **BAM_7.1–7.7**.
- **Run** the Terraform prerequisite check script, and fix your machine until every check passes.
- **Watch** Maarek SAA **Section 12 — Amazon S3 Introduction** and **Section 13 — Advanced Amazon S3**, and **complete both section quizzes**.
- **Watch** the assigned sections of the Udemy Terraform certification and AWS Terraform courses, plus five videos — Fireship, TechWorld with Nana, and **three from Anton Putra**.
- **Read** the Terraform developer docs and AWS provider docs pages for everything you build this week.
- **Rebuild** the class Terraform lab — `0-Auth.tf` and `1-VPC.tf` — and prove Terraform deployed the `app1` VPC in your AWS account.
- **Move** your Terraform state into S3, then **add** files 2–5 to build six subnets, an Internet Gateway, a NAT gateway, and route tables.
- **Destroy** the class network with a reviewed destroy plan — the NAT gateway bills by the hour.
- **Deploy** the class lab **21 times** — a new VPC name and CIDR every run — and destroy it after each one.
- **Answer** 12 Terraform interview questions with your spotter and teammates — every answer in your own words, with who you worked with and your sources.
- **Build, check, and destroy** your own Terraform VPC in a separate folder (**BAM_8.1**).
- **Explain** what Terraform did, in your own words.
- (Optional) **Go further** with seven extra-credit BAMs (**BAM_9.1–9.7**): refactoring without destroying, one NAT per AZ, automation, **change control in Jira** and an approval gate, variables, and a **module**.

**Why this matters:** `terraform destroy` is the most dangerous command you will learn this module. Running it **safely** — in the right folder, on the right state, after reading the plan — is a skill employers test for. Doing it now, on a VPC that costs nothing, is how you learn it without hurting anything.

> 🧭 **The class rhythm is IPAD: `init` → `plan` → `apply` → `destroy`.** Every Terraform section this week ends with an **IPAD check**. Each time, ask yourself three things: Which step did I **just finish**? Which step am I **on now**? Did I skip one? (The most common skip: forgetting `init` after adding a new file or backend.)

**There are no automatic failure conditions this week.** Read the requirements carefully anyway.

 

> ⚠️⚠️⚠️ **WARNING: ALL HOMEWORK MUST BE SUBMITTED — BETTER LATE THAN NEVER** ⚠️⚠️⚠️
>
> 🚨 Missing work can't be graded. **Late work still counts.** If any part of Week 7, Week 8 — or any week before them — is unfinished, finish it and turn it in. 🚨
>
> 📅 Everything for this week is due **Tuesday, December 22, 2026, at 12:00 PM Eastern Time**. Already past a deadline? Submit **anyway**, as soon as it's done.

 

---

## 2. The big picture

You aren't learning Terraform to pass a homework check. Companies pay DevOps engineers to turn infrastructure into **code that a team can review, repeat, and recover**. Here is how this week's work fits that job.

### 2.1 What this week is worth to a company

| What you did this week | What the company gets | How it sounds in an interview |
|------------------------|-----------------------|-------------------------------|
| Built a VPC from `.tf` files instead of clicks | **Identical environments** — dev, test, and prod built from the same code — and a rebuild in minutes after a disaster | "Our network is code. Rebuilding it is a `terraform apply`, not a week of tickets." |
| Read `terraform plan` before every `apply` | **Fewer outages.** Every change is visible before it happens, so it can be reviewed like any other code | "Nothing reaches AWS without a reviewed plan." |
| Moved state into **S3** with versioning, encryption, and locking | **A team can share one project safely**: no two people apply at once, and a bad state file can be rolled back | "State is remote, versioned, encrypted, and locked — nobody's laptop is a single point of failure." |
| Built public and private subnets, an IGW, and a NAT | **Security layers**: internet-facing parts are separated from internal ones | "Only the public tier touches the internet; private workloads go out through NAT and can't be reached from it." |
| Destroyed the network with a reviewed plan | **Cost control** — the NAT gateway bills by the hour — and short-lived environments that exist only while they're needed | "We tear down what we don't use. Spinning it back up costs a command, not money." |

### 2.2 Talk about it like a 99th-percentile engineer

Interviewers don't want a list of tools. They want **what you built, why, and what you'd improve**.

❌ "I know Terraform."

✅ "I built a three-AZ VPC in Terraform — six subnets, an Internet Gateway, a NAT gateway, and public and private route tables. I moved its state to a versioned, encrypted S3 backend with native locking, applied every change from a reviewed saved plan, and tore it down with a reviewed destroy plan to control NAT cost. Next I'd add one NAT gateway per AZ, so losing one AZ doesn't cut off the private subnets — and I'd weigh that against tripling the NAT cost."

That answer shows **architecture** (three AZs, public vs. private), **operations** (remote state, locking, reviewed plans), **cost awareness** (NAT), and **judgment** (a known weakness, with its trade-off).

### 2.3 Where this goes at work

At a company, the same workflow runs through a team and a pipeline:

1. An engineer changes a `.tf` file on a Git branch. ← **you are here**
2. They open a pull request, and a pipeline posts the `terraform plan` for reviewers.
3. A teammate reviews the plan — exactly what you did before typing `yes`.
4. After approval, the pipeline runs `terraform apply`, using **remote state with locking**. ← **you set this up this week**
5. Scheduled checks compare AWS with the code to catch **drift** — changes someone made by clicking.

Each week of this course adds a piece of that pipeline.

### 2.4 Decisions that make or break a top-tier engineer

Tools change every few years. These decisions don't. Each one comes up **this week**.

| The moment | Top-tier move | Why it matters | What breaks if you get it wrong |
|------------|---------------|----------------|---------------------------------|
| A plan is on your screen | **Read every line** before typing `yes` — especially anything that says *destroy* or *must be replaced* | The plan is a contract. Apply does exactly what it says | A "small" change quietly replaces a VPC, and everything inside it goes down |
| You're about to run `destroy` | Check **where you are** first: `pwd`, the region, the backend, the AWS account | `destroy` does exactly what you ask, in whatever folder and account you're in | You tear down the wrong environment — the classic career-defining mistake |
| Something just broke | **Stop.** Keep the state and the error, then ask. Never delete state to "start fresh" | A broken deploy is a ticket. A deleted state file is an incident | Terraform forgets what it built and tries to build it all again, on top of what's still running |
| A resource bills by the hour | Know **what it costs** and **when it's gone** | Cost is an engineering requirement, not an accounting problem | A forgotten NAT gateway quietly bills for weeks |
| A "quick fix" in the console is tempting | Make the change **in code**, then plan and apply | Code is the source of truth; clicks are invisible to Terraform | **Drift**: the next `apply` undoes your fix, or fails |
| Several changes are ready at once | Ship them **small and one at a time** | When something breaks, you know which change did it | Five changes go out, one breaks, and nobody knows which |
| The work is done | **Write it down**: the change ticket, your notes, the evidence | The next engineer (or future you) can see what changed and why | "It worked on my machine, I don't remember what I did" |

### 2.5 Common pitfalls — and the fundamentals that dodge them

Every one of these has happened to working engineers. Read their stories — it's cheaper than living them.

| Pitfall | What happens | The fundamental that saves you | Read the story |
|---------|--------------|--------------------------------|----------------|
| **Losing the state file** | Terraform forgets what it built and tries to create everything again | Remote, **versioned** state (Section 8.2–8.3); never delete state | Forum: [Remote state file accidental deletion](https://discuss.hashicorp.com/t/remote-state-file-accidental-deletion/22676) (HashiCorp Discuss) |
| **The forgotten NAT gateway** | A practice network bills by the hour for days or weeks | Know your costs; **destroy** after every lab (Section 8.5) | Forum: [How to avoid bill shock while learning](https://community.databricks.com/t5/data-engineering/for-dummies-how-to-avoid-bill-shock-amp-control-aws-charges/m-p/81494) — a learner finds 337 NAT gateway hours on their bill · [I forgot to release an AWS EIP](https://dev.to/nishath_jp/i-forgot-to-release-an-aws-eip-heres-how-it-cost-me-and-how-aws-helped-3jdb) |
| **Destroying the wrong thing** | A `destroy` meant for practice hits something real | Separate folders and state (BAM_8.1); `pwd` before `destroy`; read the destroy plan | [When and how to use terraform destroy safely](https://www.brainboard.co/blog/when-and-how-to-use-terraform-destroy-safely) · [How destroy goes wrong](https://runbook.academy/courses/terraform/lessons/terraform-wf-destroy/) |
| **Clicking in the console** | Terraform's state no longer matches reality (**drift**) | Change it in code; plan; apply | [5 rookie Terraform mistakes](https://dev.to/aws-builders/dont-touch-terraform-before-avoiding-these-5-rookie-mistakes-1pan) (AWS Community Builders) |
| **Renaming a resource in code** | Terraform plans to **destroy and recreate** it — even though you only changed a name | Read the plan; know that a resource's **address** is its identity (you'll feel this in the 21 runs, Section 10) | [Terraform challenges in production: rename without destroy](https://dev.to/jumptotech/project-terraform-challenges-in-production-580k) |
| **Overlapping IP ranges** | Two networks that must talk can't be connected | Subnetting and CIDR planning (Week 7) | [AWS docs: VPC CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [My first week with Terraform](https://dev.to/arbythecoder/my-first-week-with-terraform-the-struggles-nobody-talks-about-and-how-i-overcame-them-4m32) (wrong region, unread plans) |

### 2.6 You've done this before — in another job

Most of you are changing careers. Good news: the instincts that made you good at your last job are the same ones that make a good DevOps engineer.

| If you've worked as a… | You already know… | In this week's Terraform terms |
|------------------------|-------------------|--------------------------------|
| **IT / help desk tech** | Nothing changes without a ticket, an approval, and a way to undo it | `terraform plan` **is** the change ticket. BAM_9.4 makes it one — and your rollback plan is a reviewed `destroy` |
| **Mail carrier** | Every address has a ZIP code and belongs to one route; mail for "outside" goes to the main post office | A **CIDR block** is a ZIP code. A **route table** is the sorting rule. The **IGW** is the loading dock to the outside world. A **NAT** is a P.O. box: you can send mail out, but nobody outside can find your house |
| **Truck driver** | A pre-trip inspection before every run; a logbook you never fake; legal limits on weight and hours | The prerequisite check and `terraform validate` are the pre-trip. **State** is your logbook. AWS **quotas** are weight limits — and **7 runs a day** in Section 10 is your hours-of-service rule |
| **Teacher / professor** | A lesson plan before class, a rubric for grading, a sub folder so anyone could teach tomorrow | `terraform plan` is the lesson plan. The **Definition of done** is the rubric. Your notes and runbooks are the sub folder |
| **Delivery driver** | The fastest route, a photo for proof of delivery, an empty van at the end of the shift | Route tables pick the **most specific** path. Screenshots are **proof of delivery**. `terraform destroy` is emptying the van — **nothing stays on board overnight**, especially not a NAT gateway |

**Think about:** which job have *you* done? Name one habit from it that will make you better at IPAD — and one habit from it you'll need to **unlearn**.

### 2.7 Watch

| Watch | Length | Why |
|-------|--------|-----|
| TechWorld with Nana — [If I would start DevOps from 0: How would I start and what would I learn](https://youtu.be/Cpy20DnIDTI) | under 30 min | Where **infrastructure as code** sits on the road to a DevOps job, and what comes after it |

**Think about:** which row of the 2.1 table would matter most to a company that just got a surprise AWS bill? And which would matter most after an outage?

---

## 3. Folder structure (required)

Same repo and format as previous weeks — see [Aaron's example HW Repo](https://github.com/aaron-dm-mcdonald/seir-foundations-homework). Your `lesson4_vpc/` folder must be **complete**, BAM files included, and your `lesson4a_terraform/` folder holds Weeks 8 and 9.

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
    └── lesson4a_terraform/                          (Weeks 8 and 9)
        ├── README.md                                (your evidence tables — Section 12)
        ├── terraform_interview_YourNameHere.txt     (Section 11)
        ├── change_control/                          (extra credit)
        │   └── network-plan-<timestamp>.txt         (BAM_9.4, extra credit)
        ├── runs/                                    (Section 10 — 21 folders)
        │   ├── run01/
        │   │   ├── run01_resource_map.jpg
        │   │   └── tfplan-<timestamp>.txt
        │   ├── run02/
        │   ├── …
        │   └── run21/
        ├── bam9/                                    (extra credit — .tf files and scripts only)
        │   ├── run_lab.sh                           (BAM_9.3)
        │   ├── bam9_2_multinat/                     (BAM_9.2, optional: your 4-NAT.tf and 5-Route.tf)
        │   ├── bam9_6_vars/                         (BAM_9.6, optional: your .tf files)
        │   └── bam9_7_module/                       (BAM_9.7: root .tf files + modules/network/)
        ├── lesson4a_notes.md                        (Sections 7.5, 8.7, 9, 10.6, and BAM)
        └── screenshots/
            ├── Maarek_Section12_quiz.jpg
            ├── Maarek_Section13_quiz.jpg
            ├── Udemy_TFCert_Sections3-4.jpg
            ├── Udemy_AWSTF_Sections2-3.jpg
            ├── tf_prereq_check.jpg
            ├── tf_apply.jpg
            ├── tf_vpc_console.jpg
            ├── tf_bootstrap.jpg
            ├── tf_migrate.jpg
            ├── tf_network_apply.jpg
            ├── tf_network_console.jpg
            ├── tf_destroy.jpg
            ├── BAM_8.1.jpg                          (required this week)
            ├── BAM_9.1.jpg                          (extra credit)
            ├── BAM_9.2.jpg                          (extra credit)
            ├── BAM_9.2_destroy.jpg                  (extra credit)
            ├── BAM_9.3.jpg                          (extra credit)
            ├── BAM_9.4.jpg                          (extra credit)
            ├── BAM_9.5.jpg                          (extra credit)
            ├── BAM_9.5_jira.jpg                     (extra credit)
            ├── BAM_9.6.jpg                          (extra credit)
            ├── BAM_9.7.jpg                          (extra credit)
            └── BAM_9.7_destroy.jpg                  (extra credit)
```

Use these file names exactly — they are how your work gets checked.

> 🔒 Your homework repo gets **screenshots, your README, and your notes only**. **Never** copy `terraform.tfstate`, `terraform.tfstate.backup`, the `.terraform/` folder, or any `.tfvars` file into it. State files can hold account details, and your homework repo is public. The same goes for `terraform.tfvars`, saved plan files (`*.tfplan`, `*.plan`), and anything in `~/terraform-state-backups/`.

---

## 4. Required — Reading and videos

### 4.1 Udemy

| Course | What to complete | Notes |
|--------|------------------|-------|
| Udemy — **Terraform certification course:** [HashiCorp Certified Terraform Associate 004 Exam Prep Course](https://www.udemy.com/course/hashicorp-certified-terraform-associate-004/) | **Sections 3 and 4** | Course resources are in **Section 1** — download them first |
| Udemy — **AWS Terraform course:** [Terraform on AWS with SRE & IaC DevOps \| Real-World 22 Demos](https://www.udemy.com/course/terraform-on-aws-with-sre-iac-devops-real-world-demos/) | **Section 2, videos 10–16**, and **all of Section 3** | Course resources are in **Section 1** — download them first |
| Udemy — **Maarek SAA:** Stéphane Maarek's AWS Certified Solutions Architect – Associate | **Section 12 — Amazon S3 Introduction** and **Section 13 — Advanced Amazon S3**, including **each section's quiz** | Screenshot of **each completed quiz** required (below). S3 is where your Terraform state lives (Section 8) |

**Submissions:** `Udemy_TFCert_Sections3-4.jpg` and `Udemy_AWSTF_Sections2-3.jpg`

Each screenshot must show:

1. The Udemy **Course content** list with the assigned sections expanded
2. **Every assigned lecture checked off** as complete (for the AWS Terraform course: Section 2 videos 10–16 and every lecture in Section 3)
3. Your **computer's clock with the date** (taskbar or menu bar)

**Maarek SAA submissions:** `Maarek_Section12_quiz.jpg` and `Maarek_Section13_quiz.jpg`

Watch each section, then take its **section quiz**. You have to **complete** the quiz, not pass it. Each screenshot must show:

1. The **completed quiz for that section** — the results page with your **score**.
2. Your **computer's clock with the date** (taskbar or menu bar) in the same image.

> **Tip:** watch these **before** Section 8. The class 5 lab uses `plan -out`, backends, and state — the courses explain all three.

### 4.2 Videos

| Watch | Length | Why |
|-------|--------|-----|
| Fireship — [Terraform in 100 Seconds](https://youtu.be/tomUWcQ0P3k) | ~2 min | The whole idea of Terraform, fast. Watch it first |
| TechWorld with Nana — [Terraform explained in 15 mins](https://youtu.be/l5k1ai_GBDE) | ~15 min | Providers, state, and the `init` → `plan` → `apply` → `destroy` workflow, explained simply |
| Anton Putra — [Terraform Tutorial on AWS: Getting Started](https://youtu.be/Qfg6hRY4Tq0) | ⚠️ **~36 min** | Terraform **on AWS** end to end: credentials, providers, `plan`, `apply` — the same workflow as Sections 7–8 |
| Anton Putra — [Terraform AWS VPC Tutorial: Public, Private, and Isolated Subnets](https://youtu.be/TQ_V9TYoRvw) | ~23 min | The same public/private/NAT pattern as files 2–5 in Section 8, built a second way |
| Anton Putra — [How To Structure Terraform Project (3 Levels)](https://youtu.be/nMVXs8VnrF4) | ⚠️ **~41 min** | How real teams grow from one folder to **modules** and **per-environment** layouts — the thinking behind quiz question 10 and BAM_9.7 |

**Anton Putra's videos are required viewing for this class** — his content is the gold standard.

**No evidence is needed for videos.** The required homework **assumes you've watched every required video** above. If a requirement seems unclear, the answer is probably in one of them.

### 4.3 Terraform documentation

Engineers live in the docs. You use two sets all module:

- **Terraform developer docs** — [developer.hashicorp.com/terraform](https://developer.hashicorp.com/terraform): how Terraform itself works — the language, the CLI commands, state, and backends.
- **AWS provider docs** — [registry.terraform.io/providers/hashicorp/aws/latest/docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs): every AWS **resource** Terraform can build, and every argument it takes.

Read these pages. Each one maps to something you run or write this week:

| Read | Look for | Where you use it |
|------|----------|------------------|
| [What is Terraform?](https://developer.hashicorp.com/terraform/intro) | The **write → plan → apply** workflow | Everywhere |
| [AWS provider overview](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) | How the provider gets **credentials** and **region**; the `default_tags` block | `0-Auth.tf`, BAM_8.1 |
| [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) and [`aws_subnet`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/subnet) | `cidr_block`, `availability_zone`, `map_public_ip_on_launch`, `tags` | `1-VPC.tf`, `2-Subnets.tf` |
| [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) and [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) | `-out=FILE`, and applying a **saved** plan | Section 8 |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) | `bucket`, `key`, `region`, `encrypt`, `use_lockfile` | `A-backend.tf` |

> ⚠️ **Version note:** the class files pin the AWS provider to **`~> 3.0`**, but the registry opens on the **latest** version. Some arguments have changed since 3.x. For example, `vpc = true` in `4-NAT.tf` is the 3.x way to make an Elastic IP for a VPC. Use the registry's **version dropdown** to read the docs for the version `terraform init` installed.

---

## 5. Required — Finish ALL of Week 7, including every BAM

The [Week 7 homework](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md) is part of this week's work. Its **required** sections and its **Be A Man** items (**BAM_7.1–7.7**) are **all required now**. Follow the Week 7 posting for the steps and screenshot rules — they haven't changed — with these updates:

> 🔗 **Already finished Week 7? Don't repost anything.** In your `lesson4a_terraform/README.md`, add a **link** to your Week 7 folder on GitHub — for example, `https://github.com/YourGitHubName/seir-foundations-homework/tree/main/module1/lesson4_vpc` — and list any Week 7 items you added or fixed since. Only **new or missing** Week 7 work goes in this week.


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
| **BAM_7.5** — teardown ticket | 10 | **Required.** Set the ticket's due date to **December 22, 2026** |
| **BAM_7.6** — Jira backlog with Python | 10 | **Required** |
| **BAM_7.7** — VPC runbook Steps 0–3 | 10 | **Required.** Still Steps 0–3 only |

Use the Week 7 **Definition of done** (Section 11) as your checklist. Every box — required **and** extra credit — must be checked.

✅ Week 7's `README.md` lists every item with a file, and every file exists in `screenshots/`.  
❌ "I'll do the BAMs later." This week, they **are** the homework.

---

## 6. Required — Terraform prerequisite check (from Week 8)

**Submission:** `tf_prereq_check.jpg`

Already passed this for Week 8? It counts — make sure `tf_prereq_check.jpg` is in your repo, and skip to Section 7.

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

### 6.1 If a check fails

Don't guess and don't skip it. Go back to the **class 8 install document** and work through it until your machine is configured correctly, then run the script again.

**Don't have the class 8 install document?** Reach out to the **class admins** and ask for it. That's what they're there for.

| The script says | Where to look |
|-----------------|---------------|
| `ERROR: 'aws --version' failed` | Class 8 install document — install the AWS CLI |
| `ERROR: 'aws configure list' shows required settings are not set` | Run `aws configure` as the install document shows |
| `ERROR: 'aws sts get-caller-identity' failed` | Your AWS credentials are wrong or expired — install document, `aws configure` section |
| `ERROR: 'terraform --version' failed` | Class 8 install document — install Terraform (Chocolatey on Windows, Homebrew on Mac) |

### 6.2 What the screenshot must show

1. The output of `whoami && date`
2. **Every** section of the script passing: `AWS CLI is installed`, `AWS CLI is configured`, `AWS authentication successful`, `Terraform is installed` with its version, the **TheoWAF** directory, and `Successfully downloaded .gitignore`
3. Your **computer's clock with the date**

> 🔒 The script prints your `aws sts get-caller-identity` result. **Blur your 12-digit AWS account number** and the ARN before you upload the screenshot.

---

## 7. Required — Rebuild the class Terraform lab (from Week 8)

**Submissions:** `tf_apply.jpg`, `tf_vpc_console.jpg`, the **Section 7.4** evidence table, and the **Section 7.5** notes

Already finished this for Week 8? It counts — make sure both screenshots, the table, and your notes are in your repo.

A successful lab means **Terraform deployed a resource in your own AWS account.** You build exactly what class built — no more:

| File | What it does |
|------|--------------|
| [`0-Auth.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/0-Auth.tf) | Tells Terraform to use the **AWS provider** (version `~> 3.0`) in **`eu-west-1`** (Ireland) |
| [`1-VPC.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/1-VPC.tf) | Creates **one VPC**, `aws_vpc.app1`, with CIDR **`10.32.0.0/16`** and tags `Name = app1`, `Service = application1`, `Owner = Chewbacca`, `Planet = Mustafar` |

### 7.1 Set up the folder — only two files

Terraform reads **every** `.tf` file in the folder it runs in. The `class5` repo folder holds many later files (subnets, NAT, load balancer…), so copying the whole folder would make Terraform try to build all of them.

1. Make a `class5` folder inside your TheoWAF Terraform folder (the prerequisite script created `~/Documents/TheoWAF/class8/SEIR_Foundations/AWS/Terraform`).
2. Put **only** `0-Auth.tf` and `1-VPC.tf` in it. Copy them exactly as they are in the repo.
3. **Do not** copy `A-backend.tf`. It points at an S3 bucket (`mylocalterraform`) that isn't yours, and this week's state stays **local**.

✅ `ls` in your `class5` folder shows `0-Auth.tf` and `1-VPC.tf` (plus Terraform's own files after `init`).  
❌ `ls` shows `2-Subnets.tf`, `3-IGW.tf`, `A-backend.tf`, or anything else.

### 7.2 Run the build

📖 **Docs:** [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) · [`terraform init`](https://developer.hashicorp.com/terraform/cli/commands/init) · [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) · [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) · [`terraform state list`](https://developer.hashicorp.com/terraform/cli/commands/state/list) · [`terraform state show`](https://developer.hashicorp.com/terraform/cli/commands/state/show)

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
- Already worked through Section 8 (or did it in class)? Your folder and state include more files and resources now. That's expected — **don't remove them**. Your screenshots just need to show `aws_vpc.app1` in `state list` and its `state show`.

> ⚠️ **Don't destroy anything yet, and do not delete `terraform.tfstate`.** Section 8 moves this state to S3 and builds the rest of the network on top of this VPC. You destroy everything — with a reviewed plan — at the **end** of Section 8.

> 🧭 **IPAD check:** you just finished **Apply** (`init` ✅ `plan` ✅ `apply` ✅). **Destroy** waits until the end of Section 8. Did you **read** the plan before typing `yes`?

### 7.3 What the screenshots must show

| Screenshot | It must show |
|------------|--------------|
| `tf_apply.jpg` | `whoami && date`; the result of `terraform apply` — either **`Apply complete! Resources: 1 added, 0 changed, 0 destroyed.`** or **`No changes.`**; `terraform state list` showing `aws_vpc.app1` (only that, unless you've already done Section 8); and `terraform state show aws_vpc.app1` with the VPC **`id`** and **`cidr_block = "10.32.0.0/16"`**. Your computer's clock must be visible |
| `tf_vpc_console.jpg` | The AWS console in **Europe (Ireland) `eu-west-1`** → **VPC → Your VPCs → `app1`**, with its **VPC ID**, **IPv4 CIDR `10.32.0.0/16`**, and its **Tags** tab (`Owner = Chewbacca`, `Planet = Mustafar`). Your computer's clock must be visible |

Long output? Use two terminal windows or scroll — but every item above must be readable in `tf_apply.jpg`.

| Rule | Result |
|------|--------|
| The VPC ID in `tf_apply.jpg` doesn't match the VPC ID in `tf_vpc_console.jpg` | Those screenshots do not count |
| The console screenshot isn't in **`eu-west-1`**, or the VPC isn't `10.32.0.0/16` | That screenshot does not count |
| `terraform state list` shows more than `aws_vpc.app1`, and you haven't done Section 8 yet | Partial credit at most — you built more than the lab |
| The VPC was created by clicking in the console, not by Terraform | No credit for Section 7 |

### 7.4 Evidence table (put this in your `lesson4a_terraform/README.md`)

| Date (local) | Time zone | Region | VPC ID | CIDR | Terraform version | AWS provider version | `apply` result | Screenshots |
|--------------|-----------|--------|--------|------|-------------------|----------------------|----------------|-------------|
| 2026-12-05 | America/Chicago | eu-west-1 | vpc-0abc123example | 10.32.0.0/16 | 1.x.x | 3.x.x | Apply complete! Resources: 1 added | `screenshots/tf_apply.jpg`, `screenshots/tf_vpc_console.jpg` |

(The row is an example — replace it with your real values. Your **Terraform version** comes from `terraform version`. Your **AWS provider version** is the one `terraform init` printed when it installed `hashicorp/aws`. It's also in the `.terraform.lock.hcl` file.)

### 7.5 Notes — `lesson4a_notes.md`

Start the file with a section called **What Terraform did**. In **at least 5 sentences**, in your own words, explain:

- What `terraform init` downloaded, and why it needed to.
- What `terraform plan` told you would happen, **before** anything changed in AWS.
- What `aws_vpc.app1` means — the **type**, the **name**, and how Terraform uses them.
- Where your **state** lives right now, and why you must not delete it.
- Anything that went wrong — in the prerequisite check or the build — and how you fixed it.

Then add two short lists: **Mistakes I made** and **Commands I now know by heart**.

> 🏛️ **Well-Architected check:** you just created infrastructure from **code**, not clicks. That's the AWS Well-Architected **Reliability** best practice [REL07-BP01 — Use automation when obtaining or scaling resources](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_adapt_to_changes_autoscale_adapt.html), whose desired outcome is managing infrastructure as code, kept in version control. Reading the plan **before** typing `yes` is the habit behind [REL08-BP05 — Deploy changes with automation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_tracking_change_management_automated_changemgmt.html). See Topic 4 in the Deep dive.

---

## 8. Required — The class 5 lab: remote state, outputs, subnets, IGW, NAT, and routes

**Submissions:** `tf_bootstrap.jpg`, `tf_migrate.jpg`, `tf_network_apply.jpg`, `tf_network_console.jpg`, `tf_destroy.jpg`, the **Section 8.6** evidence table, and the **Section 8.7** notes

**Finish Section 7 first.** This lab continues the **same** `class5` folder and the **same** `app1` VPC. Follow the class [runbook](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/Runbook.md) for the details; this section lists what you must do and prove.

| File | Where it goes | What it does |
|------|---------------|--------------|
| [`outputs.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/lesson_files/outputs.tf) | `class5/` | Prints values Terraform knows — the VPC ID and CIDR, then subnet and IGW IDs once you uncomment those blocks |
| [`create_s3.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/bootstrap_state/create_s3.tf), [`outputs.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/bootstrap_state/outputs.tf), [`terraform.tfvars.example`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/bootstrap_state/terraform.tfvars.example) | `class5/bootstrap_state/` | A **separate** Terraform project that creates your **S3 state bucket** (versioned, encrypted, public access blocked) |
| [`A-backend.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/class5_tonight/lesson_files/A-backend.tf) — from `lesson_files`, **not** the old one in `class5/` | `class5/` | Tells Terraform to keep state in **your** bucket at `class5/terraform.tfstate`, with S3 state locking |
| [`2-Subnets.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/2-Subnets.tf) | `class5/` | **Six subnets**: public `10.32.1–3.0/24` and private `10.32.11–13.0/24` across `eu-west-1a/b/c` |
| [`3-IGW.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/3-IGW.tf) | `class5/` | One **Internet Gateway**, attached to `app1` |
| [`4-NAT.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/4-NAT.tf) | `class5/` | One **Elastic IP** and one **NAT gateway**, in the public subnet in `eu-west-1a` |
| [`5-Route.tf`](https://github.com/BalericaAI/tf_demo/blob/main/class5/5-Route.tf) | `class5/` | A **public** route table (`0.0.0.0/0 → IGW`), a **private** route table (`0.0.0.0/0 → NAT`), and **six associations** |

📖 **Docs for this lab:**

| Resource or command | Provider / developer docs |
|---------------------|---------------------------|
| Bootstrap bucket | [`aws_s3_bucket`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket) · [`aws_s3_bucket_versioning`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_versioning) · [`aws_s3_bucket_public_access_block`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_public_access_block) · [`aws_s3_bucket_server_side_encryption_configuration`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_server_side_encryption_configuration) · [`aws_s3_object`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_object) |
| Backend and migration | [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) · [`terraform init`](https://developer.hashicorp.com/terraform/cli/commands/init) (`-migrate-state`) · [State](https://developer.hashicorp.com/terraform/language/state) |
| Network (files 2–5) | [`aws_subnet`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/subnet) · [`aws_internet_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/internet_gateway) · [`aws_eip`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/eip) · [`aws_nat_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/nat_gateway) · [`aws_route_table`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table) · [`aws_route_table_association`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table_association) |
| Workflow | [`terraform fmt`](https://developer.hashicorp.com/terraform/cli/commands/fmt) · [`terraform validate`](https://developer.hashicorp.com/terraform/cli/commands/validate) · [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) · [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) · [`terraform output`](https://developer.hashicorp.com/terraform/cli/commands/output) · [`terraform destroy`](https://developer.hashicorp.com/terraform/cli/commands/destroy) |

> 💸⚠️ **COST WARNING: THE NAT GATEWAY BILLS BY THE HOUR.** A NAT gateway — and the Elastic IP attached to it — are charged for **every hour** they exist, plus data. Don't build files 4–5 until you can finish the lab **and** the destroy (8.5) in the same sitting. Never leave the class network up overnight.

### 8.1 Outputs

Copy `lesson_files/outputs.tf` into `class5/`. Then:

```bash
terraform fmt
terraform validate
terraform plan
terraform apply
terraform output
```

The plan must change **no resources** — outputs only. `terraform output` must print your `vpc_id` and `vpc_cidr = "10.32.0.0/16"`.

### 8.2 Create your S3 state bucket (bootstrap)

1. **Back up your local state** first, **outside** any Git repo:

   ```bash
   mkdir -p "$HOME/terraform-state-backups"
   cp terraform.tfstate "$HOME/terraform-state-backups/class5-before-s3.tfstate"
   ```

2. Put the three bootstrap files in `class5/bootstrap_state/`. Copy `terraform.tfvars.example` to `terraform.tfvars` and set `student_id` to your own lowercase ID (3–24 letters, numbers, hyphens).
3. From **inside `bootstrap_state/`**:

   ```bash
   whoami && date
   terraform init
   terraform plan -out=bootstrap.tfplan
   terraform show bootstrap.tfplan
   terraform apply bootstrap.tfplan
   terraform output
   aws s3api get-bucket-versioning --bucket "$(terraform output -raw bucket_name)"
   ```

The plan must be **5 to add** (bucket, versioning, public access block, encryption, folder marker) and **no VPC**.

**Screenshot `tf_bootstrap.jpg`:** `whoami && date`, `Apply complete! Resources: 5 added`, the `terraform output` values (`bucket_name`, `state_key = "class5/terraform.tfstate"`), versioning `"Status": "Enabled"`, and your computer's clock.

> 🔒 Your bucket name contains your **12-digit AWS account number**. **Blur the account number** everywhere it appears — the bucket name, `aws_account_id`, and the S3 URIs.

### 8.3 Move your state into S3

> 🧭 **IPAD check:** `terraform init -migrate-state` is an **init** step — any time the backend changes, you're back at **I**.

1. Back in **`class5/`**, move the **old** `A-backend.tf` (bucket `mylocalterraform`) **out** of the folder. Put the `lesson_files` version in its place, and change **only** `bucket` to your bucket name from 7.2.
2. Run:

   ```bash
   whoami && date
   pwd
   terraform init -migrate-state
   ```

   Terraform asks whether to copy your existing state to the S3 backend. **Read the prompt.** Type `yes` only if it's copying **from local** **to your bucket**.
3. Prove the state is really in S3, and that nothing changed in AWS:

   ```bash
   aws s3api head-object --bucket YOUR_BUCKET_NAME --key class5/terraform.tfstate
   terraform state list
   terraform plan -detailed-exitcode; echo "exit code: $?"
   ```

`terraform plan -detailed-exitcode` must print **`exit code: 0`** (no changes). If Terraform wants to create a **new** VPC, **stop** — your state didn't migrate. Ask an admin before doing anything else.

**Never** use `-force-copy`, `-reconfigure`, `terraform state push`, or `terraform import` here.

**Screenshot `tf_migrate.jpg`:** the `init -migrate-state` success message, `head-object` succeeding on `class5/terraform.tfstate`, `state list` showing `aws_vpc.app1`, **`exit code: 0`**, and your computer's clock. (Blur the account number.)

### 8.4 Add files 2–5: subnets, IGW, NAT, and routes

1. Copy `2-Subnets.tf`, `3-IGW.tf`, `4-NAT.tf`, and `5-Route.tf` into `class5/`.
2. In `outputs.tf`, **uncomment** the `public_subnet_ids`, `private_subnet_ids`, and `internet_gateway_id` blocks.
3. Run:

   ```bash
   whoami && date
   terraform fmt
   terraform validate
   terraform plan -out=network.tfplan
   terraform show network.tfplan
   terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"
   ```

4. ⭐ **Extra credit — change control first (BAM_9.4).** Doing BAM_9.4? Post that `network-plan-<timestamp>.txt` to Jira as a change control ticket **now**, before you apply. Not doing it? Keep the `.txt` anyway — it's your record of what you approved.
5. Apply the plan you just posted:

   ```bash
   terraform apply network.tfplan
   terraform state list
   terraform output
   ```

> 🧭 **IPAD check:** **Plan** ✅ → (change control, if you're doing BAM_9.4) → **Apply** ✅. Next: **Destroy** (8.5).

Read the plan **before** you apply it:

✅ **`Plan: 17 to add, 0 to change, 0 to destroy.`** — 6 subnets, 1 IGW, 1 Elastic IP, 1 NAT gateway, 2 route tables, 6 associations. (If the subnets and IGW are already in your state from class, it's **10 to add**.)  
❌ Anything **to destroy**, or a plan that **replaces** `aws_vpc.app1` — **stop**, don't apply, and ask an admin.

The NAT gateway takes a few minutes to create. That's normal.

`terraform state list` must show **18** resources: 1 VPC, 6 subnets, 1 IGW, 1 Elastic IP, 1 NAT gateway, 2 route tables, and 6 route table associations.

| Screenshot | It must show |
|------------|--------------|
| `tf_network_apply.jpg` | `whoami && date`, **`Apply complete! Resources: 17 added`** (or 10), the **18** resources in `terraform state list`, and `terraform output` with the VPC, subnet, and IGW IDs. Your computer's clock must be visible |
| `tf_network_console.jpg` | The AWS console in **`eu-west-1`** → **VPC → Your VPCs → `app1` → Resource map**, showing **6 subnets**, the **public** and **private** route tables, the **Internet Gateway**, and the **NAT gateway**. Your computer's clock must be visible |

> 🏛️ **Well-Architected check:** public subnets route to the **IGW**; private subnets reach out only through the **NAT**. That's [SEC05-BP01 — Create network layers](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec_network_protection_create_layers.html). But there's only **one** NAT gateway, in `eu-west-1a`. Under [REL10-BP01 — Deploy the workload to multiple locations](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_fault_isolation_multiaz_region_system.html), what happens to the private subnets in `1b` and `1c` if `1a` goes down? (Answer it in your notes.)

### 8.5 Destroy the class network — with a reviewed plan

Class infrastructure is **torn down at the end of every lab**, and this one has a NAT gateway billing by the hour. Destroy it the professional way — save the plan, read it, then apply it:

```bash
whoami && date
pwd
terraform plan -destroy -out=destroy.tfplan
terraform show destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

✅ The destroy plan says **`18 to destroy`**, and every resource in it is in `class5` (`aws_vpc.app1`, its subnets, IGW, NAT, Elastic IP, route tables).  
❌ The plan mentions your **S3 bucket**, or you're in `bootstrap_state/` — **stop**. Type nothing, and check `pwd`.

After the destroy:

- `terraform state list` prints **nothing**.
- **VPC → NAT gateways** shows the NAT as **Deleted**, and **EC2 → Elastic IPs** no longer lists the `nat` address.
- **Keep** your S3 bucket and `bootstrap_state/` — **don't destroy them**. Your empty state now lives in S3, and next class picks up from there. (An S3 bucket holding a tiny state file costs fractions of a cent.)

**Screenshot `tf_destroy.jpg`:** `whoami && date`, the destroy plan's **`18 to destroy`**, **`Destroy complete! Resources: 18 destroyed.`**, the empty `state list`, and your computer's clock.

> 🧭 **IPAD check:** **Destroy** ✅. All four steps done — and `terraform state list` is empty. Your S3 bucket stays.

### 8.6 Evidence table (put this in your `lesson4a_terraform/README.md`)

| Date (local) | Time zone | Bucket name (account number blurred) | State key | VPC ID | NAT gateway ID | Resources added (8.4) | Resources destroyed (8.5) | Screenshots |
|--------------|-----------|--------------------------------------|-----------|--------|----------------|-----------------------|---------------------------|-------------|
| 2026-12-12 | America/Chicago | seir-tfstate-XXXXXXXXXXXX-chewbacca01 | class5/terraform.tfstate | vpc-0abc123example | nat-0abc123example | 17 | 18 | `tf_bootstrap.jpg`, `tf_migrate.jpg`, `tf_network_apply.jpg`, `tf_network_console.jpg`, `tf_destroy.jpg` |

(The row is an example — replace it with your real values. Keep the account number as `XXXXXXXXXXXX`.)

### 8.7 Notes — `lesson4a_notes.md`

Add a section called **Remote state and the network**. In **at least 5 sentences**, explain:

- Why the S3 bucket is built by a **separate** Terraform project (`bootstrap_state/`) instead of in `class5/`.
- What `terraform init -migrate-state` moved, from where to where — and how `head-object` and **exit code 0** proved it worked.
- The difference between the **Internet Gateway** and the **NAT gateway**, and why the public and private route tables point at different ones.
- Your answer to the Well-Architected question in 8.4: what happens to the private subnets in `1b` and `1c` if `1a` goes down?
- Why you destroyed the network at the end, and what you kept (and why).

| Rule | Result |
|------|--------|
| The bucket name or account number isn't blurred in a screenshot | That screenshot does not count — re-upload it blurred |
| `tf_migrate.jpg` shows a plan to create a new VPC instead of **exit code 0** | No credit for 7.3 — your state didn't migrate |
| `tf_network_apply.jpg` shows fewer than 18 resources in `state list` | Partial credit at most |
| No `tf_destroy.jpg`, or the NAT gateway is still running | No credit for 7.5 — and destroy it **now** |

---

## 9. Required — BAM_8.1: Your own Terraform VPC — build it, check it, destroy it

**Submission:** `BAM_8.1.jpg`

BAM_8.1 was extra credit in Week 8. **This week it's mandatory.** Like every BAM, it assumes you've watched or read at least half of the deep dive (Section 13). Already did it for Week 8? It counts — make sure `BAM_8.1.jpg` and your notes are in your repo.

Here you run the full **build → check → destroy** cycle on a VPC of your own, in a **separate folder**, with its **own local** state file. Destroying here can never touch the class network or its S3 state.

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

> 🧭 **IPAD check:** you ran all four — `init`, `plan`, `apply`, `destroy` — in a folder of your own. Which step did you almost skip?

Your screenshot must show `whoami && date`, the `state show` output with **your** CIDR and the **`Owner = Chewbacca`** tag, **`Destroy complete! Resources: 1 destroyed.`**, the empty `state list`, and your computer's clock.

In `lesson4a_notes.md`, add a section called **My own VPC (BAM_8.1)**, and record:

- Your practice VPC's ID and CIDR.
- Your `Owner` tag came from `default_tags`, not from `1-VPC.tf`. Where does Terraform show that?
- In 2–3 sentences: why does keeping this in a **separate folder** keep the class VPC safe?

> ✅ After this BAM, **VPC → Your VPCs** in `eu-west-1` shows `app1` (the class VPC) and **no** `bam8-…` VPC.

| Rule | Result |
|------|--------|
| The practice VPC's CIDR isn't your Week 7 `10.1<birth-year digits>.0.0/16` | That screenshot does not count |
| The `destroy` output names `aws_vpc.app1` (the class VPC) | No credit — and tell an admin right away |
| No `Destroy complete! Resources: 1 destroyed.` | That screenshot does not count — the VPC must be gone |
| `bam8_mine` is inside the `class5` folder | Partial credit at most — it must be a separate folder |

> 🏛️ **Well-Architected check:** building and destroying the same VPC from code, on demand, is what [REL07-BP01 — Use automation when obtaining or scaling resources](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_adapt_to_changes_autoscale_adapt.html) is about: infrastructure you can recreate exactly, any time. See Topic 4 in the Deep dive.

---

## 10. Required — Deploy the class lab 21 times

**Submissions:** for **each** run `NN` (01–21): `runs/runNN/runNN_resource_map.jpg` and `runs/runNN/tfplan-<timestamp>.txt` — **42 files** — plus the Section 10.5 table and the Section 10.6 notes

Doing something once is learning. Doing it 21 times is **skill**. Every run, you build the **whole class lab** (files 0–5) under a **new name** and a **new CIDR**, prove it, and destroy it. By run 21, IPAD should feel automatic.

 

> ⚠️⚠️⚠️ **WARNING: NO MORE THAN 7 RUNS IN ONE DAY — AND DESTROY AFTER EVERY RUN** ⚠️⚠️⚠️
>
> 🚨 Runs beyond **7 on the same calendar day** (judged by the timestamp in each plan's file name) **don't count**. Skipping `terraform destroy` between runs leaves VPCs, NAT gateways, and Elastic IPs behind — and AWS limits how many of those you can have in a region, so the next `apply` **fails**. 🚨
>
> 📅 21 runs at 7 a day takes **at least 3 days**. Start by **Saturday, December 19** — earlier is better. A failed run or a slow destroy can cost you a day.

 

> 💸 **Cost:** every run creates a NAT gateway and an Elastic IP, and AWS bills NAT gateways by the hour (partial hours count as full hours). If you destroy promptly after each run, all 21 runs together should cost **roughly a dollar or two**. Leave one up overnight and it costs more than all 21 combined.

📖 **Docs:** [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) (`-out`) · [`terraform show`](https://developer.hashicorp.com/terraform/cli/commands/show) · [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) · [`terraform destroy`](https://developer.hashicorp.com/terraform/cli/commands/destroy) · [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) · [`aws_subnet`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/subnet) · [`aws_nat_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/nat_gateway) · [Resource addresses](https://developer.hashicorp.com/terraform/cli/state/resource-addressing)

### 10.1 Set up the run folder

1. Make a new folder **next to** `class5`, called `class5_21runs` (inside your TheoWAF Terraform folder).
2. Copy **only** these six files into it from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5): `0-Auth.tf`, `1-VPC.tf`, `2-Subnets.tf`, `3-IGW.tf`, `4-NAT.tf`, `5-Route.tf`.
3. **No** `A-backend.tf` and **no** `outputs.tf`. This folder uses its **own local state**, completely separate from `class5/` and your S3 bucket.

### 10.2 The run table

Every run changes **two things**: the **name** and the **VPC CIDR**.

- **Name:** the Terraform resource name **and** the AWS `Name` tag. Run `NN` uses `runNN` (`run01`, `run02` … `run21`).
- **CIDR:** run 1 starts at **your Week 7 VPC CIDR** (`10.1<birth-year digits>.0.0/16`), and each run adds **1** to the second octet. Run 21 is your Week 7 number **+ 20**.

| Run | Terraform resource | AWS `Name` tag | VPC CIDR (example: Week 7 VPC = `10.180.0.0/16`) |
|-----|--------------------|----------------|--------------------------------------------------|
| 1 | `aws_vpc.run01` | `run01` | `10.180.0.0/16` |
| 2 | `aws_vpc.run02` | `run02` | `10.181.0.0/16` |
| … | … | … | … |
| 21 | `aws_vpc.run21` | `run21` | `10.200.0.0/16` |

**Before run 1**, make two find-and-replace changes across **all six files**:

| Find | Replace with | Why |
|------|--------------|-----|
| `app1` | `run01` | Renames the VPC resource, **every reference** to it (`aws_vpc.app1.id` in files 2, 3, and 5), and its `Name` tag |
| `10.32.` | `10.180.` (your Week 7 number) | Re-addresses the VPC **and** all six subnets so they fit inside it |

**Before each next run**, do the same with the next values — for example `run01` → `run02` and `10.180.` → `10.181.`.

- **VS Code:** **Edit → Replace in Files** (`Ctrl+Shift+H`, or `Cmd+Shift+H` on Mac), limited to the `class5_21runs` folder.
- **Git Bash / Linux:** `sed -i 's/run01/run02/g; s/10\.180\./10.181./g' *.tf`
- **macOS Terminal:** `sed -i '' 's/run01/run02/g; s/10\.180\./10.181./g' *.tf`

✅ `grep -n "run02\|10.181." *.tf` shows the new name in `1-VPC.tf`, `2-Subnets.tf`, `3-IGW.tf`, and `5-Route.tf`, and the new CIDR in `1-VPC.tf` and `2-Subnets.tf`.  
❌ `terraform validate` says **Reference to undeclared resource** — you renamed the VPC but missed a reference. Search for the old name.

### 10.3 Each run — IPAD

From inside `class5_21runs`:

```bash
whoami && date

# I — init (first run only, or after you add a file)
terraform init

# P — plan, saved with a timestamp, then saved as text
PLAN="tfplan-$(date +%s)"
terraform plan -out="$PLAN.plan"
terraform show -no-color "$PLAN.plan" > "$PLAN.txt"

# A — apply the saved plan
terraform apply "$PLAN.plan"
terraform state list
#   → take the Resource map screenshot now (10.4)

# D — destroy, and confirm nothing is left
terraform destroy
terraform state list
```

The `PLAN=` line is the class sample code — `terraform plan -out="tfplan-$(date +%s).plan"` — with the file name kept in a variable, so `show` and `apply` use the exact same plan.

- Every plan must say **`Plan: 18 to add, 0 to change, 0 to destroy.`** — 1 VPC, 6 subnets, 1 IGW, 1 Elastic IP, 1 NAT gateway, 2 route tables, 6 associations.
- If a plan shows **anything to change or destroy**, the last run wasn't destroyed. **Stop**, run `terraform destroy` on the old state, and start the run again.
- `terraform destroy` must say **`Destroy complete! Resources: 18 destroyed.`**, and the final `state list` must be empty. The NAT gateway takes a few minutes to delete — let it finish.

> 🧭 **IPAD check (every run):** did you `init` (first run)? Is this plan **18 to add** — not 17, not 19? Did you **destroy** before renaming for the next run?

### 10.4 Evidence for each run

Put both files for run `NN` in `lesson4a_terraform/runs/runNN/` in your homework repo:

| File | It must show |
|------|--------------|
| `runNN_resource_map.jpg` | The AWS console in **`eu-west-1`** → **VPC → Your VPCs → `runNN` → Resource map**: the VPC named **`runNN`** with **this run's CIDR**, its **6 subnets**, **2 route tables**, the **IGW**, and the **NAT gateway**. Your computer's clock must be visible |
| `tfplan-<timestamp>.txt` | The text of **this run's** plan: `aws_vpc.runNN`, this run's CIDR, and **`Plan: 18 to add`** |

Commit only the `.txt`. **Never** commit the binary `.plan` file.

### 10.5 Evidence table (put this in your `lesson4a_terraform/README.md`)

| Run | Date (local) | Terraform resource | `Name` tag | VPC CIDR | Plan file | Plan says | Destroyed? | Screenshot |
|-----|--------------|--------------------|------------|----------|-----------|-----------|------------|------------|
| 01 | 2026-12-10 | `aws_vpc.run01` | run01 | 10.180.0.0/16 | `tfplan-1765400000.txt` | 18 to add | Yes — 18 destroyed | `runs/run01/run01_resource_map.jpg` |
| 02 | 2026-12-10 | `aws_vpc.run02` | run02 | 10.181.0.0/16 | `tfplan-1765401800.txt` | 18 to add | Yes — 18 destroyed | `runs/run02/run02_resource_map.jpg` |
| … | | | | | | | | |
| 21 | | | | | | | | |

(The first rows are examples — replace them with your real values. The table has **21 rows**.)

### 10.6 Notes — `lesson4a_notes.md`

Add a section called **21 runs**. In **at least 5 sentences**, explain:

- How long run 1 took compared with run 21, and **which IPAD step** got faster the most.
- What broke along the way — a missed reference, a leftover resource, a quota error — and how you fixed it.
- Why renaming `aws_vpc.app1` to `aws_vpc.run01` would make Terraform **destroy and recreate** a VPC that already existed. (Hint: a resource's address is its identity.)

| Rule | Result |
|------|--------|
| More than **7** plan timestamps fall on the same calendar day | Only the first 7 of that day count |
| A run's name or CIDR doesn't match the run table | That run doesn't count |
| A plan file shows anything other than **18 to add, 0 to change, 0 to destroy** | That run doesn't count — something was left over |
| The same plan file or screenshot is used for two runs | Neither run counts |
| The Resource map's VPC name or CIDR doesn't match its plan file | That run doesn't count |

---

## 11. Required — Terraform interview quiz

**Submission:** `terraform_interview_YourNameHere.txt`

Twelve questions an interviewer could ask after reading "Terraform" on your résumé: **3 easy, 6 medium, 3 hard**.

**This quiz is collaborative.** Work through it with your **spotter** and your **teammates** — talk each answer through out loud, the way you'd prep for a real interview loop. Then **each of you writes your own answer, in your own words**, in **3–6 sentences**, as if you were speaking to the interviewer. Discussing together is encouraged; copying a teammate's wording is not.

For **every** question, record:

- **Worked with:** the full names of everyone you discussed **this question** with (or `Solo` if you worked it alone).
- **Sources:** every source you used for **this question** — docs pages, videos (with the time), forum posts, and **AI chats** (a share link, or the exact prompt and the tool's name).
- **Doc link:** for **every medium and hard question**, at least one link to the **Terraform developer docs** or the **AWS provider docs** that backs up your answer.

```text
TERRAFORM INTERVIEW QUIZ — YourNameHere
Spotter: <name>
Teammates I worked with this week: <names>

Q1:
Answer:
Worked with:
Sources:

Q4:
Answer:
Worked with:
Sources:
Doc link:
...
```

✅ "A provider is a plugin that teaches Terraform how to talk to one platform's API. In our class files, `0-Auth.tf` asks for `hashicorp/aws` with `version = "~> 3.0"`, which means any 3.x release but not 4.0…"  
❌ "A provider is a provider." — or anything pasted from an AI or a teammate without your own words. An interviewer asks follow-up questions; copied answers fall apart.

| Rule | Result |
|------|--------|
| An answer has no **Worked with** or **Sources** line | That answer doesn't count |
| Two students' answers match word for word | Neither answer counts |
| An AI chat helped, but isn't listed in **Sources** | That answer doesn't count |
| A medium or hard answer has no **Doc link** | That answer doesn't count |

> 🔒 Sharing an AI chat link? Open it first and check that it has no keys, tokens, account numbers, or `.env` contents.

### 11.1 Easy (1–3)

1. What is **infrastructure as code**, and what problem does Terraform solve that clicking in the AWS console doesn't?
2. Walk me through **IPAD**: what do `terraform init`, `plan`, `apply`, and `destroy` each do? Which of them **change real infrastructure**?
3. What is a **provider**? Where is it configured in the class 5 files, and what does `version = "~> 3.0"` mean?

### 11.2 Medium (4–9)

4. What is **Terraform state**? What's in it, and why must it never go in a public Git repo?

   > 💡 **Hint:** think about what Terraform would do on the next `plan` if the state disappeared — and what an attacker could learn from it.

5. Why move state to a **remote backend** like S3? What do **bucket versioning** and **`use_lockfile`** each protect you from?

   > 💡 **Hint:** one protects against two people changing things at once; the other protects against a bad or deleted state file.

6. You rename `aws_vpc.app1` to `aws_vpc.run01` and run `terraform plan`. What does the plan show, and **why**? How could you rename it **without** destroying anything?

   > 💡 **Hint:** you did this 21 times. Then look up the `moved` block in the developer docs.

7. How does Terraform know to create the **VPC before the subnets**? Why does `4-NAT.tf` still need `depends_on`?

   > 💡 **Hint:** look at what `aws_vpc.app1.id` inside a subnet block tells Terraform. Then ask what the NAT gateway needs that it never references directly.

8. What's the difference between `terraform plan` + `terraform apply`, and `terraform plan -out=FILE` + `terraform apply FILE`? Why does change control (BAM_9.4) depend on the second way?

   > 💡 **Hint:** what could change in AWS between the plan you approved and the apply?

9. A teammate changes a route table **in the console**. What will your next `terraform plan` show? What is that called, and how should the team handle it?

   > 💡 **Hint:** the word starts with **d**. Is the console change or the code the "truth"?

### 11.3 Hard (10–12)

10. **Design:** you need the same network for **dev, staging, and prod** — without copy-pasting files three times. How would you structure it? Compare at least two approaches and their trade-offs.

    > 💡 **Hint:** look up input variables, modules, and workspaces in the developer docs. Where would each environment's **state** live?

11. **Resilience vs. cost:** the class network has **one** NAT gateway, in `eu-west-1a`. What happens to the private subnets in `1b` and `1c` if `1a` fails? How would you change the Terraform to fix it, what would the plan show, and what would it cost?

    > 💡 **Hint:** one NAT per AZ means `count` or `for_each`, and a private route table per AZ. Multiply the hourly NAT cost.

12. **Incident:** `terraform apply` fails halfway — the NAT gateway was created, but the route tables weren't. What state is your infrastructure in? What do you do next, and what must you **never** do?

    > 💡 **Hint:** run `plan` again and read it. Think about what's in state now. And the "never" is in Section 2.4.

---

## 12. Evidence table (put this in your `lesson4a_terraform/README.md`)

| Item | File | Done? |
|------|------|-------|
| Maarek SAA — Section 12 (Amazon S3 Introduction) quiz completed | `screenshots/Maarek_Section12_quiz.jpg` | Yes / No |
| Maarek SAA — Section 13 (Advanced Amazon S3) quiz completed | `screenshots/Maarek_Section13_quiz.jpg` | Yes / No |
| Udemy — Terraform certification course, Sections 3–4 | `screenshots/Udemy_TFCert_Sections3-4.jpg` | Yes / No |
| Udemy — AWS Terraform course, Section 2 (videos 10–16) and Section 3 | `screenshots/Udemy_AWSTF_Sections2-3.jpg` | Yes / No |
| Week 7 — everything, including BAM_7.1–7.7 | `../lesson4_vpc/` (every file in Section 3) | Yes / No |
| Terraform prerequisite check — every check passing | `screenshots/tf_prereq_check.jpg` | Yes / No |
| Terraform build — apply, state list, state show | `screenshots/tf_apply.jpg` | Yes / No |
| VPC `app1` in the console, `eu-west-1` | `screenshots/tf_vpc_console.jpg` | Yes / No |
| Terraform build evidence table (Section 7.4) | in this README | Yes / No |
| Notes: What Terraform did | `lesson4a_notes.md` | Yes / No |
| Class 5 lab — S3 bucket bootstrapped | `screenshots/tf_bootstrap.jpg` | Yes / No |
| Class 5 lab — state migrated to S3, exit code 0 | `screenshots/tf_migrate.jpg` | Yes / No |
| Class 5 lab — files 2–5 applied, 18 resources | `screenshots/tf_network_apply.jpg`, `screenshots/tf_network_console.jpg` | Yes / No |
| Class 5 lab — network destroyed with a reviewed plan | `screenshots/tf_destroy.jpg` | Yes / No |
| Class 5 lab evidence table (Section 8.6) | in this README | Yes / No |
| Notes: Remote state and the network | `lesson4a_notes.md` | Yes / No |
| 21 deployments — resource map + plan text for each run | `runs/run01/` … `runs/run21/` | Yes / No |
| 21 deployments evidence table (Section 10.5) | in this README | Yes / No |
| Notes: 21 runs | `lesson4a_notes.md` | Yes / No |
| Terraform interview quiz (12 questions, collaborative — names and sources on every answer) | `terraform_interview_YourNameHere.txt` | Yes / No |
| **BAM_8.1** — my own VPC built, checked, and destroyed | `screenshots/BAM_8.1.jpg` | Yes / No |
| Notes: My own VPC (BAM_8.1) | `lesson4a_notes.md` | Yes / No |

Under the table, add:

- **Link to my Week 7 folder on GitHub** (if Week 7 was already submitted):
- **Week 7 and Week 8 items I finished this week** (list them — be honest; late is fine, missing is not):
- **My change control ticket key (BAM_9.4, extra credit):**
- **Did the prerequisite script pass on the first try? If not, what did you fix?**
- **My class VPC ID (`app1`) from Terraform:**
- **Confirmation that the class network (and its NAT gateway) is destroyed, and my S3 state bucket is kept:**
- **My practice VPC's CIDR (BAM_8.1), and confirmation that it's destroyed:**

---

## 13. Deep dive (no submission)

Nothing to turn in for this section. **BAM work assumes you've watched or read at least half of the deep-dive content**, so don't skip it. These are for students who want to go further — and for anyone who wants next class to feel easy.

### Topic 1 — What Terraform is and how it works

| Read | Watch |
|------|-------|
| [HashiCorp: What is Terraform?](https://developer.hashicorp.com/terraform/intro) | The whiteboard video on the same page — HashiCorp co-founder **Armon Dadgar** explains Terraform |
| [Terraform Registry: `aws_vpc` resource](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) | |
| [Terraform developer docs — home](https://developer.hashicorp.com/terraform) and [AWS provider docs — home](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) | |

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

### Topic 3 — Remote state, backends, and NAT gateways

| Read | What it covers |
|------|----------------|
| [Terraform: the S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) | How `bucket`, `key`, `region`, and `use_lockfile` in `A-backend.tf` work, and the IAM permissions the backend needs |
| [Terraform: `terraform init`](https://developer.hashicorp.com/terraform/cli/commands/init) | What `-migrate-state` does — and why `-reconfigure` is different |
| [AWS: Pricing for NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html) and [Amazon VPC pricing](https://aws.amazon.com/vpc/pricing/) | Why the NAT gateway is the one resource in this lab that costs real money |
| [`aws_nat_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/nat_gateway) and [`aws_route_table`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table) | How `4-NAT.tf` and `5-Route.tf` are built — and the **Example Usage** sections, which show the same patterns |
| [State](https://developer.hashicorp.com/terraform/language/state) | What state is for, and why Terraform can't work without it |

**Think about:** the S3 backend docs recommend turning on **bucket versioning**. Your bootstrap did. If someone corrupted `class5/terraform.tfstate`, how would versioning save you?

### Topic 4 — The AWS Well-Architected Framework: infrastructure as code

The **Well-Architected Framework** is AWS's official set of best practices, organized into six pillars ([overview](https://aws.amazon.com/architecture/well-architected/), [the six pillars](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)). Three of its best practices describe exactly what Terraform gives you:

| Read | Pillar | What it says | Where you did it this week |
|------|--------|--------------|----------------------------|
| [REL07-BP01 — Use automation when obtaining or scaling resources](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_adapt_to_changes_autoscale_adapt.html) | Reliability | Manage your infrastructure **as code**, kept in **version control** | Sections 7 and 8 — your whole network came from `.tf` files, not clicks |
| [REL08-BP05 — Deploy changes with automation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_tracking_change_management_automated_changemgmt.html) | Reliability | Automate deployments so human error can't creep in; **manual changes** are an anti-pattern | Section 8 — `plan -out`, `show`, then `apply` the saved plan, every time |
| [OPS05-BP01 — Use version control](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops_dev_integ_version_control.html) | Operational excellence | Track every change, so you can always go back to a known good version | The `tf_demo` repo itself — every `.tf` file is in Git |

**Think about:** REL08-BP05 lists "manual changes" as an anti-pattern. If you changed the `app1` VPC's tags by **clicking** in the console, what would `terraform plan` say next time?


### Topic 5 — Full-length Terraform courses (free)

Want to go deeper? These are complete courses. Pick **one**, and watch it alongside the Udemy sections.

| Watch | Length | Best for |
|-------|--------|----------|
| KodeKloud — [Terraform Tutorial for Beginners: Complete Step by Step Guide](https://youtu.be/YcJ9IeukJL8) | ⚠️ **~2 hours** | HCL basics, providers, variables, and state — with free hands-on labs |
| freeCodeCamp — [Terraform Course: Automate your AWS cloud infrastructure](https://youtu.be/SLB_c_ayRMo) | ⚠️ **~2 hours** | Building a full AWS network and server with Terraform, step by step |
| Abhishek Veeramalla — [Terraform Zero to Hero](https://youtube.com/playlist?list=PLdpzxOOAlwvI0O4PeKVV1-yJoX2AqIWuf) | ⚠️ **Playlist — 13 videos** | A day-by-day series from basics to modules and remote state |

**Lab hook:** in the freeCodeCamp course (or Anton's VPC tutorial from Section 4.2), find the moment they create a **NAT gateway**. How many do they build — one, or one per AZ? Compare that to `4-NAT.tf`.

### Topic 6 — Modules: write it once, use it everywhere

A **module** is a folder of `.tf` files that something else calls. You've been writing one all along — every folder you run Terraform in is the **root module**. BAM_9.7 turns files 1–5 into a **child module**.

| Read | What it covers |
|------|----------------|
| [Modules overview](https://developer.hashicorp.com/terraform/tutorials/modules/module) (HashiCorp tutorial) | What problems modules solve, root vs. child modules, and best practices |
| [Build and use a local module](https://developer.hashicorp.com/terraform/tutorials/modules/module-create) (HashiCorp tutorial) | The standard module layout — `main.tf`, `variables.tf`, `outputs.tf`, `README.md` — and calling it with `source = "./modules/…"` |
| [`module` block reference](https://developer.hashicorp.com/terraform/language/block/module) | Every argument of a `module` block, and how `module.<name>.<output>` works |
| [Refactoring with `moved` blocks](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) | Moving resources into a module **without** destroying them (BAM_9.1 and 9.6) |
| [Terraform modules explained](https://www.freecodecamp.org/news/terraform-modules-explained/) (freeCodeCamp) | A plain-English walkthrough, with links to go further |
| [Terraform modules — tutorials and examples](https://kodekloud.com/blog/understanding-terraform-modules/) (KodeKloud) | Why modules reduce duplication, with a free hands-on lab |

| Watch | Length |
|-------|--------|
| Abhishek Veeramalla — **Day-3: Terraform Modules — Write your First Module**, in the [Terraform Zero to Hero playlist](https://youtube.com/playlist?list=PLdpzxOOAlwvI0O4PeKVV1-yJoX2AqIWuf) | ⚠️ **Playlist** — watch Day-3 |
| Anton Putra — **How To Structure Terraform Project (3 Levels)** — required, in Section 4.2 | ⚠️ **~41 min** |

**Lab hook:** in BAM_9.7, the `moved` blocks turn an **18 destroy / 18 create** plan into **0 / 0 / 0**. Which resource **type** in the class network would hurt most to replace in production — and why?

### Topic 7 — Variables: one codebase, many values

| Read | What it covers |
|------|----------------|
| [Input variables](https://developer.hashicorp.com/terraform/language/values/variables) | `type`, `default`, `description`, `validation`, `sensitive` — and the **precedence** order when the same variable is set in more than one place |
| [Customize Terraform configuration with variables](https://developer.hashicorp.com/terraform/tutorials/cli/variables) (HashiCorp tutorial) | Hands-on: parameterize an AWS VPC with variables, string interpolation, and validation |
| [Terraform variables: types and use cases](https://kodekloud.com/blog/terraform-variables/) (KodeKloud) | `-var`, `-var-file`, `TF_VAR_` environment variables, and `.tfvars` files, with a free lab |

| Watch | Length |
|-------|--------|
| KodeKloud — the **Input Variables** and **Using Variables** chapters (with labs) in [Terraform Tutorial for Beginners](https://youtu.be/YcJ9IeukJL8) (Topic 5) | ⚠️ **~2 hours** total — jump to the variables chapters |

**Research points:**

- Variable **precedence**: if `second_octet` is set by a `TF_VAR_` environment variable, a `.tfvars` file, **and** `-var`, which wins?
- What does `sensitive = true` hide — and what does it **not** hide? (Hint: look at state.)

**Lab hook:** BAM_9.6 replaces Section 10's find-and-replace with two variables. Which parts of the 21 runs **couldn't** a variable replace?

### Topic 8 — Environments: dev, staging, and prod

Real companies run the same infrastructure several times — **dev** to experiment, **staging** to test, **prod** for customers. There are two main ways to do it in Terraform, and engineers argue about them a lot.

| Approach | How it works | The catch |
|----------|--------------|-----------|
| **CLI workspaces** | One folder, one backend, a separate state file per workspace (`terraform workspace new dev`) | Every environment shares the **same backend and credentials**, and it's easy to apply in the wrong workspace |
| **A folder per environment** | `envs/dev/`, `envs/stage/`, `envs/prod/`, each calling the **same module** with its own variables and **its own backend** | A little repeated wiring — but environments are fully separate |

| Read | What it covers |
|------|----------------|
| [Manage workspaces overview](https://developer.hashicorp.com/terraform/cli/workspaces) (HashiCorp) | What CLI workspaces are — and HashiCorp's own warning about using them to separate environments that need different credentials and access controls |
| [How to manage multiple environments with Terraform using workspaces](https://www.gruntwork.io/blog/how-to-manage-multiple-environments-with-terraform-using-workspaces) (Gruntwork, Yevgeniy Brikman) | The drawbacks of workspaces, from the author of *Terraform: Up & Running* |
| [Terraform workspaces vs. file layout for environment isolation](https://dev.to/stephanie_makori_845bb2c0/terraform-workspaces-vs-file-layout-for-environment-isolation-370k) (dev.to) | One engineer tries both approaches side by side |
| [The curious case of Terraform workspaces](https://dev.to/aws-builders/the-curious-case-of-terraform-workspaces-3llo) (AWS Community Builders) | The other side: when workspaces **are** the right tool |
| Forum: [Should I use workspaces to separate dev / test / prod?](https://groups.google.com/g/terraform-tool/c/t6VmbXukx84) (Terraform Google Group) | Engineers debating the question — and pointing to a classic post on keeping **one state file per environment** |

| Watch | Length |
|-------|--------|
| Anton Putra — **How To Structure Terraform Project (3 Levels)** — required, in Section 4.2 | ⚠️ **~41 min** |
| Abhishek Veeramalla — the **workspaces** episode in the [Terraform Zero to Hero playlist](https://youtube.com/playlist?list=PLdpzxOOAlwvI0O4PeKVV1-yJoX2AqIWuf) | ⚠️ **Playlist** |

**Think about:** you're the engineer on call. Which would you rather have at 2 a.m. — `terraform workspace show` telling you you're in `prod`, or a terminal prompt that says `~/infra/envs/prod`? Why? (This is quiz question 10.)

---

## 14. "Be A Man" (BAM) extra credit

**The Week 7 and Week 8 BAMs are mandatory now** (Sections 5 and 9). **This week's BAMs — BAM_9.1 to BAM_9.7 — are extra credit.** All of them take the class lab one step closer to how real teams run Terraform. Like every BAM, they **assume you've watched or read at least half of the deep-dive content** (Section 13) — especially **Topics 6–8** (modules, variables, and environments).

| Item | Where it is | Screenshot | Done? |
|------|-------------|------------|-------|
| BAM_7.1–7.7 (mandatory) | Section 5 (steps in the [Week 7 homework](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md)) | `../lesson4_vpc/screenshots/BAM_7.*.jpg` | Yes / No |
| BAM_8.1 (mandatory) | Section 9 | `screenshots/BAM_8.1.jpg` | Yes / No |

 

> ⚠️⚠️⚠️ **WARNING: EVERY BAM THAT BUILDS SOMETHING ENDS WITH `terraform destroy`** ⚠️⚠️⚠️
>
> 🚨 BAM_9.2, 9.3, 9.5, 9.6, and 9.7 create **NAT gateways**, which bill by the hour. **Do each one in a single sitting and destroy before you stop.** A BAM without its destroy screenshot doesn't count. 🚨
>
> 📅 Extra credit is due with the homework: **Tuesday, December 22, 2026, at 12:00 PM Eastern Time**.

 

**Rules for every BAM:**

- **Every BAM screenshot must prove its time:** terminal screenshots show `whoami && date`, and every screenshot shows your **computer's clock with the date**.
- Each BAM gets its **own folder** next to `class5` (inside your TheoWAF Terraform folder), with its **own local state** — never inside `class5` or `class5_21runs`, and never with `A-backend.tf`.
- Put the **code** you wrote in `lesson4a_terraform/bam9/` in your homework repo — **`.tf` files and scripts only**. Never state, `.terraform/`, `.tfvars`, or plan files.
- Add a **BAM** section to `lesson4a_notes.md`, with your answers for each item.
- 🧭 Every BAM is IPAD again. Adding a module or changing a backend sends you back to **`init`**.

### BAM_9.1 — Rename a resource without destroying it

**Submission:** `BAM_9.1.jpg`

In the 21 runs, every rename meant a new VPC. That's fine for practice. In production, renaming a VPC that has servers inside it would **destroy all of them**. The `moved` block tells Terraform "same thing, new name."

📖 **Docs:** [Refactoring with `moved` blocks](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [Resource addresses](https://developer.hashicorp.com/terraform/cli/state/resource-addressing)

This one is **free** — it uses your BAM_8.1 folder, which builds one empty VPC and no NAT gateway.

1. In `bam8_mine`, build your VPC again:

   ```bash
   whoami && date
   terraform plan -out=mine.plan
   terraform apply mine.plan
   terraform state list
   ```

2. In `1-VPC.tf`, rename the resource from `aws_vpc.mine` to `aws_vpc.bam9`. Run `terraform plan` and **read it — don't apply it**. It should say **`1 to add, 0 to change, 1 to destroy`**.
3. Add a new file, `moved.tf`:

   ```hcl
   # moved.tf — BAM_9.1: the VPC was renamed in code, not replaced in AWS.
   moved {
     from = aws_vpc.mine
     to   = aws_vpc.bam9
   }
   ```

4. Plan again. Now it must say `aws_vpc.mine has moved to aws_vpc.bam9` and **`Plan: 0 to add, 0 to change, 0 to destroy.`** Apply that plan, then:

   ```bash
   terraform state list        # shows aws_vpc.bam9 — same VPC ID as before
   terraform destroy           # 1 destroyed
   terraform state list        # empty
   ```

Your screenshot must show **both** plan summary lines (the `1 to destroy` one from step 2 and the `0 to destroy` one from step 4), `terraform state list` showing `aws_vpc.bam9`, and **`Destroy complete! Resources: 1 destroyed.`**

In `lesson4a_notes.md`, answer: if `aws_vpc.mine` had **17 resources** inside it (like the class network), what would the step-2 plan have done to them? How does this connect to quiz question 6?

---

### BAM_9.2 — One NAT gateway per Availability Zone

**Submission:** `BAM_9.2.jpg` and `BAM_9.2_destroy.jpg`

The class network has **one** NAT gateway, in `eu-west-1a`. If that AZ fails, the private subnets in `1b` and `1c` lose the internet too. Fix it — and find out what resilience costs.

📖 **Docs:** [`count`](https://developer.hashicorp.com/terraform/language/meta-arguments/count) · [`aws_nat_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/nat_gateway) · [`aws_route_table`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table) · [Amazon VPC pricing](https://aws.amazon.com/vpc/pricing/)

1. Make a folder called `bam9_2_multinat`. Copy files `0-Auth.tf` through `5-Route.tf` from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5) into it, unchanged.
2. Replace **all of** `4-NAT.tf` with:

   ```hcl
   # 4-NAT.tf — BAM_9.2: one Elastic IP + one NAT gateway PER AZ.
   # COST: three NAT gateways bill three times the hourly rate. Destroy when done.

   locals {
     # Same order everywhere: index 0 = 1a, 1 = 1b, 2 = 1c.
     public_subnet_ids = [
       aws_subnet.public-eu-west-1a.id,
       aws_subnet.public-eu-west-1b.id,
       aws_subnet.public-eu-west-1c.id,
     ]
     private_subnet_ids = [
       aws_subnet.private-eu-west-1a.id,
       aws_subnet.private-eu-west-1b.id,
       aws_subnet.private-eu-west-1c.id,
     ]
   }

   resource "aws_eip" "nat" {
     count = 3
     vpc   = true # provider 3.x syntax, same as the class file

     tags = {
       Name  = "nat-${count.index}"
       Owner = "Chewbacca"
     }
   }

   resource "aws_nat_gateway" "nat" {
     count         = 3
     allocation_id = aws_eip.nat[count.index].id
     subnet_id     = local.public_subnet_ids[count.index] # NAT lives in a PUBLIC subnet

     tags = {
       Name  = "nat-${count.index}"
       Owner = "Chewbacca"
     }

     depends_on = [aws_internet_gateway.igw] # hidden dependency: needs the IGW first
   }
   ```

3. In `5-Route.tf`, **delete** the `aws_route_table` `"private"` block and the three `aws_route_table_association` `"private-eu-west-1…"` blocks. Keep everything `public`. Then add:

   ```hcl
   # One private route table per AZ, each pointing at the NAT in the SAME AZ.
   resource "aws_route_table" "private" {
     count  = 3
     vpc_id = aws_vpc.app1.id

     route {
       cidr_block     = "0.0.0.0/0"
       nat_gateway_id = aws_nat_gateway.nat[count.index].id
     }

     tags = {
       Name  = "private-${count.index}"
       Owner = "Chewbacca"
     }
   }

   resource "aws_route_table_association" "private" {
     count          = 3
     subnet_id      = local.private_subnet_ids[count.index]
     route_table_id = aws_route_table.private[count.index].id
   }
   ```

4. IPAD: `terraform init`, then `terraform plan -out=multinat.plan`. Count it yourself before you trust it: **1** VPC + **6** subnets + **1** IGW + **3** EIPs + **3** NATs + **1** public and **3** private route tables + **6** associations = **`Plan: 24 to add`**. Apply the saved plan.
5. Screenshot the VPC **Resource map**, then `terraform destroy` (**24 destroyed**) and screenshot that.

`BAM_9.2.jpg` must show the Resource map with **3 NAT gateways** and **4 route tables**. `BAM_9.2_destroy.jpg` must show `whoami && date` and **`Destroy complete! Resources: 24 destroyed.`**

In `lesson4a_notes.md`:

- Look up the **NAT gateway hourly price for Europe (Ireland)** on the [Amazon VPC pricing page](https://aws.amazon.com/vpc/pricing/). Work out the monthly hourly cost (× 730 hours) for **1** NAT gateway vs **3**. Show your math and the date you checked.
- In 3+ sentences: when is the extra cost worth it, and when isn't it? (Hint: a practice lab vs. a store that takes payments.)
- The pricing page also lists a newer **Regional NAT Gateway**. In 2 sentences, what is it, and how might it change this design?

---

### BAM_9.3 — Automate the 21 runs (with a human at every gate)

**Submission:** `BAM_9.3.jpg` and `bam9/run_lab.sh`

Section 10 is the same steps 21 times — the kind of repetition engineers automate. But automation that types `yes` for you is how outages happen. This script does the boring parts and **stops for a human at every decision**.

📖 **Docs:** [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) · [`terraform show`](https://developer.hashicorp.com/terraform/cli/commands/show) · [Automating Terraform](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform)

Save this as `run_lab.sh` **inside `class5_21runs`**, then run `chmod +x run_lab.sh`. On Windows, use **Git Bash**.

```bash
#!/usr/bin/env bash
# run_lab.sh — BAM_9.3: one IPAD run of the class lab, with a human at every gate.
#
# Usage (from inside class5_21runs):
#   ./run_lab.sh <run number 1-21> <your Week 7 second octet, e.g. 180>
#   ./run_lab.sh 4 180      -> renames to run04, CIDR 10.183.0.0/16
#
# What it does, in IPAD order:
#   0. Safety checks: right folder, empty state, no more than 7 runs today.
#   -  Renames the VPC resource + Name tag and re-addresses the CIDRs.
#   I. terraform init + validate
#   P. terraform plan -out=tfplan-<epoch>.plan, saved as text too.
#      Stops unless the plan says "18 to add, 0 to change, 0 to destroy."
#      Stops until YOU type the run name (you read the plan first).
#   A. terraform apply of that exact saved plan. Pauses for your screenshot.
#   D. terraform destroy (it asks you to type yes), then checks state is empty.
#
# The script never types "yes" for you, and never deletes state.
# Docs: https://developer.hashicorp.com/terraform/cli/commands/plan
#       https://developer.hashicorp.com/terraform/cli/commands/show
#       https://developer.hashicorp.com/terraform/cli/commands/destroy

set -euo pipefail

if [ $# -ne 2 ]; then
  echo "Usage: ./run_lab.sh <run number 1-21> <Week 7 second octet, e.g. 180>"
  exit 1
fi

RUN=$1
BASE=$2
NN=$(printf "%02d" "$RUN")
NEW_NAME="run${NN}"
NEW_OCTET=$((BASE + RUN - 1))

echo "== $(whoami) | $(date) | run ${NN} -> aws_vpc.${NEW_NAME}, 10.${NEW_OCTET}.0.0/16"

# ---------- 0. Safety checks ----------
if [ "$(basename "$PWD")" != "class5_21runs" ]; then
  echo "STOP: run this from inside class5_21runs (you are in $PWD)."
  exit 1
fi

if [ -n "$(terraform state list 2>/dev/null || true)" ]; then
  echo "STOP: state is not empty. Destroy the last run first:  terraform destroy"
  exit 1
fi

# Count today's plans by the epoch in each file name (same rule as Section 10).
TODAY=$(date +%F)
COUNT=0
for f in tfplan-*.txt; do
  [ -e "$f" ] || continue
  ts=${f#tfplan-}; ts=${ts%.txt}
  d=$(date -d "@$ts" +%F 2>/dev/null || date -r "$ts" +%F)   # GNU/Git Bash || macOS
  if [ "$d" = "$TODAY" ]; then COUNT=$((COUNT + 1)); fi
done
if [ "$COUNT" -ge 7 ]; then
  echo "STOP: you already have $COUNT runs today. The limit is 7. Come back tomorrow."
  exit 1
fi

# ---------- Rename + re-address ----------
CUR_NAME=$(grep -oE 'resource "aws_vpc" "[^"]+"' 1-VPC.tf | cut -d'"' -f4)
CUR_OCTET=$(grep -oE '"10\.[0-9]+\.0\.0/16"' 1-VPC.tf | cut -d. -f2)

if [ -z "$CUR_NAME" ] || [ -z "$CUR_OCTET" ]; then
  echo "STOP: couldn't find the VPC name or CIDR in 1-VPC.tf."
  exit 1
fi

if [ "$CUR_NAME" != "$NEW_NAME" ] || [ "$CUR_OCTET" != "$NEW_OCTET" ]; then
  echo "== Renaming ${CUR_NAME} -> ${NEW_NAME} and 10.${CUR_OCTET}. -> 10.${NEW_OCTET}."
  # -i.bak works with both GNU sed (Linux, Git Bash) and BSD sed (macOS).
  sed -i.bak "s/${CUR_NAME}/${NEW_NAME}/g; s/10\.${CUR_OCTET}\./10.${NEW_OCTET}./g" ./*.tf
  rm -f ./*.tf.bak
fi

# ---------- I: init ----------
terraform init -input=false
terraform validate

# ---------- P: plan, saved + as text ----------
PLAN="tfplan-$(date +%s)"
terraform plan -input=false -out="${PLAN}.plan"
terraform show -no-color "${PLAN}.plan" > "${PLAN}.txt"

if ! grep -q "Plan: 18 to add, 0 to change, 0 to destroy." "${PLAN}.txt"; then
  echo "STOP: this plan is not '18 to add, 0 to change, 0 to destroy'."
  echo "Something was left over or a reference was missed. Read ${PLAN}.txt."
  rm -f "${PLAN}.plan" "${PLAN}.txt"   # a failed plan doesn't count toward today's 7
  exit 1
fi

echo
echo "== Plan saved: ${PLAN}.txt (18 to add). READ IT before you continue."
read -r -p "Type ${NEW_NAME} to apply this exact plan (anything else stops): " ANSWER
if [ "$ANSWER" != "$NEW_NAME" ]; then
  echo "Stopped before apply. Nothing was built."
  rm -f "${PLAN}.plan" "${PLAN}.txt"   # an unapplied plan doesn't count toward today's 7
  exit 1
fi

# ---------- A: apply the saved plan ----------
terraform apply "${PLAN}.plan"
echo "== Resources in state: $(terraform state list | wc -l | tr -d ' ') (expect 18)"
echo
echo ">> Screenshot NOW: VPC console (eu-west-1) -> ${NEW_NAME} -> Resource map, with your clock showing."
read -r -p "Press Enter when your screenshot is saved... " _

# ---------- D: destroy ----------
terraform destroy          # Terraform shows the destroy plan and asks YOU to type yes
if [ -n "$(terraform state list 2>/dev/null || true)" ]; then
  echo "WARNING: state is NOT empty. Run terraform destroy again before the next run."
  exit 1
fi
rm -f "${PLAN}.plan"       # never commit binary plans; the .txt is your evidence

echo "== Run ${NN} complete: ${PLAN}.txt + your screenshot -> runs/${NEW_NAME}/ in your homework repo."
```

Use it like this, for example for run 4 when your Week 7 VPC is `10.180.0.0/16`:

```bash
./run_lab.sh 4 180
```

It refuses to start if you're in the wrong folder, if the last run wasn't destroyed, or if you already have 7 runs today. It stops if the plan isn't exactly **18 to add**, waits for you to type the run name before applying, pauses for your screenshot, and lets **you** type `yes` to destroy.

**Your job:**

1. Read every line. Above each `# ----------` section, add a comment **in your own words** saying what it protects you from.
2. **Add one feature:** after a successful destroy, the script appends that run's row to `run_log.md`, in the same format as the Section 10.5 table (run, date, resource, Name tag, CIDR, plan file, "18 to add", "Yes — 18 destroyed").
3. Use it for **at least 3** of your 21 runs. Those runs count for Section 10 like any other — the same rules apply.

Your screenshot must show one full scripted run: the `Type runNN to apply` prompt, the apply, the destroy, `Run NN complete`, and your new `run_log.md` row.

In `lesson4a_notes.md`, answer: the script could add `-auto-approve` to `apply` and `destroy` and run all 21 unattended. Why doesn't it? Name one thing that could go wrong.

---

### BAM_9.4 — Change control: post your Terraform plan to Jira

**Submission:** `BAM_9.4.jpg`, `change_control/network-plan-<timestamp>.txt`, and your ticket key in the README

On a real team, a plan isn't applied until someone approves it. In BAM_7.3 you wrote a change request by hand. This week, **the Terraform plan itself becomes the change request**, posted to Jira by code. It's the same Jira API you used with `jira.py` in Lesson 3.

> 🧭 **IPAD check:** this happens **between Plan and Apply** (step 4 of Section 8.4): the ticket must exist **before** `terraform apply network.tfplan`. Already applied without one? Post a **fresh** plan, apply it, then destroy again as in Section 8.5.

📖 **Docs:**

| Read | What it covers |
|------|----------------|
| [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan) | `-out=FILE` — saving a plan so the one you approve is the one you apply |
| [`terraform show`](https://developer.hashicorp.com/terraform/cli/commands/show) | `-no-color` — turning a saved plan into plain text a reviewer can read |
| [Jira Cloud REST API: Create issue](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-post) | The `POST /rest/api/3/issue` call the script makes |
| [Jira Cloud REST API: Add attachment](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-issue-issueidorkey-attachments-post) and [Atlassian KB: add an attachment using the REST API](https://support.atlassian.com/jira/kb/how-to-add-an-attachment-to-a-jira-cloud-issue-using-rest-api/) | Why attachments need `multipart/form-data` and the `X-Atlassian-Token: no-check` header |
| [Basic auth for REST APIs](https://developer.atlassian.com/cloud/jira/platform/basic-auth-for-rest-apis/) | How your email + API token sign every request |

**Set up**

1. Use your **`SEIR-Net_YourNameHere`** Jira space from BAM_7.2, and write down its key.
2. Put your Jira settings — `JIRA_SITE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`, the same ones `jira.py` uses — in a `.env` file **outside every Git repo** (for example `~/seir/.env`).
3. Install the two packages once: `python3 -m pip install requests python-dotenv`
4. Save the script below as `tfplan_to_jira.py` in your `class5/` folder.

> 🔒 **Never** put your API token in the script, in a Terraform file, or in a commit. If the plan text contains a **12-digit number** (possibly your AWS account number), the script stops and makes you check it first.

**Post the change control**

From `class5/`, using the plan text you saved in Section 8.4:

```bash
whoami && date
python3 tfplan_to_jira.py --project YOURKEY --plan-txt network-plan-1765263000.txt --dry-run
python3 tfplan_to_jira.py --project YOURKEY --plan-txt network-plan-1765263000.txt --verify --env-file ~/seir/.env
python3 tfplan_to_jira.py --project YOURKEY --plan-txt network-plan-1765263000.txt --env-file ~/seir/.env
```

(Use **your** file name — the number is the timestamp `date +%s` gave you.)

The script creates a **Task** titled `CR: Terraform plan — 17 to add, 0 to change, 0 to destroy (…)`, labelled `change-request` and `terraform-plan`. The description uses the Week 7 CR headings (**WHAT IS CHANGING**, **WHY**, **IMPLEMENTATION PLAN**, **VALIDATION PLAN**, **ROLLBACK PLAN**, **RISK AND COST**, **APPROVER**), filled in from your plan, and the full plan `.txt` is attached.

Then go back to Section 8.4, step 5, and apply.

```python
#!/usr/bin/env python3
"""Week 9 — post a Terraform plan to Jira as a change control (CR) ticket.

What it does:
  1. Reads a plan you saved as text:
       terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"
  2. Pulls out the plan summary ("Plan: 17 to add, 0 to change, 0 to destroy.")
     and every resource Terraform will create / change / destroy.
  3. Creates a Task in your Jira space, labelled change-request, with the CR
     headings from Week 7 (BAM_7.3) filled in from the plan.
  4. Attaches the full plan .txt to the ticket.

Install:   python3 -m pip install requests python-dotenv
Configure: the SAME Jira settings you used for jira.py (JIRA_SITE_URL, JIRA_EMAIL,
           JIRA_API_TOKEN) in a .env file. Keep that .env OUTSIDE every Git repo.
Run:
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --dry-run
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --verify --env-file ~/seir/.env
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --env-file ~/seir/.env

Docs:
  Create issue:   https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-post
  Add attachment: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-issue-issueidorkey-attachments-post
  terraform show: https://developer.hashicorp.com/terraform/cli/commands/show
"""

import argparse
import os
import re
import sys
from urllib.parse import urlparse

TIMEOUT_SECONDS = 30
LABELS = ["change-request", "terraform-plan"]
MAX_LISTED = 40  # resources listed in the description; the full plan is attached

ACTION_RE = re.compile(r"^\s*# (\S+) (will be created|will be destroyed|will be updated in-place|must be replaced|will be read during apply)", re.MULTILINE)
SUMMARY_RE = re.compile(r"Plan: (\d+) to add, (\d+) to change, (\d+) to destroy")
ACCOUNT_RE = re.compile(r"\b\d{12}\b")  # a 12-digit AWS account number


# ---------- read the plan --------------------------------------------------

def read_plan(path):
    if not os.path.isfile(path):
        sys.exit(f"STOP: {path} not found. Save it first with:\n"
                 '  terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"')
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if "\x1b[" in text:
        sys.exit("STOP: the plan has color codes. Re-save it with terraform show -no-color.")
    return text


def parse_plan(text):
    """Return (summary_dict, [(address, action), ...])."""
    m = SUMMARY_RE.search(text)
    if m:
        summary = {"add": int(m.group(1)), "change": int(m.group(2)), "destroy": int(m.group(3))}
    elif "No changes." in text:
        summary = {"add": 0, "change": 0, "destroy": 0}
    else:
        sys.exit("STOP: no 'Plan: X to add, Y to change, Z to destroy.' line found. "
                 "Is this really the output of terraform show on a saved plan?")
    actions = [(a, act.replace("will be ", "").replace("must be ", "")) for a, act in ACTION_RE.findall(text)]
    return summary, actions


def build_ticket(summary, actions, plan_name, why):
    s = summary
    headline = f"{s['add']} to add, {s['change']} to change, {s['destroy']} to destroy"
    types = {a.split(".")[0] for a, _ in actions}
    listed = [f"{act:<20} {addr}" for addr, act in actions[:MAX_LISTED]]
    if len(actions) > MAX_LISTED:
        listed.append(f"... and {len(actions) - MAX_LISTED} more (see the attached plan)")

    risk = ["Every resource is created from a reviewed, saved plan file."]
    if "aws_nat_gateway" in types or "aws_eip" in types:
        risk.append("COST: the NAT gateway and its Elastic IP bill by the hour. Destroy after the lab.")
    if s["destroy"] > 0:
        risk.append(f"RISK: this plan DESTROYS {s['destroy']} resource(s). Confirm each one before approving.")
    if s["change"] > 0:
        risk.append(f"RISK: this plan CHANGES {s['change']} existing resource(s) in place.")

    sections = [
        ("WHAT IS CHANGING", [f"Terraform plan: {headline}.", f"Plan file: {plan_name}"] + listed),
        ("WHY", [why]),
        ("IMPLEMENTATION PLAN", [f"After approval: terraform apply on the saved plan that produced {plan_name}.",
                                 "Do not re-plan between approval and apply."]),
        ("VALIDATION PLAN", ["terraform state list shows every resource above.",
                             "VPC -> Your VPCs -> Resource map matches the plan."]),
        ("ROLLBACK PLAN", ["terraform plan -destroy -out=destroy.tfplan, review it, then terraform apply destroy.tfplan.",
                           "Confirm NAT gateway is Deleted and the Elastic IP is released."]),
        ("RISK AND COST", risk),
        ("APPROVER", ["(classmate or admin name — add in a comment)"]),
    ]
    title = f"CR: Terraform plan — {headline} ({plan_name})"[:255]
    return title, sections


# ---------- Jira -----------------------------------------------------------

def adf(sections):
    """Atlassian Document Format: one heading + a code block per CR section."""
    content = []
    for heading, lines in sections:
        content.append({"type": "heading", "attrs": {"level": 3},
                        "content": [{"type": "text", "text": heading}]})
        content.append({"type": "codeBlock", "attrs": {},
                        "content": [{"type": "text", "text": "\n".join(lines) or " "}]})
    return {"type": "doc", "version": 1, "content": content}


class Jira:
    def __init__(self, project, env_file):
        import requests  # imported here so --dry-run needs no packages
        from dotenv import load_dotenv
        if env_file:
            if not os.path.isfile(env_file):
                sys.exit(f"STOP: --env-file {env_file} not found.")
            load_dotenv(env_file)
        else:
            load_dotenv()
        self.requests = requests
        self.site = os.getenv("JIRA_SITE_URL", "").rstrip("/")
        self.auth = (os.getenv("JIRA_EMAIL", ""), os.getenv("JIRA_API_TOKEN", ""))
        self.project = project
        host = urlparse(self.site).hostname or ""
        if not host.endswith(".atlassian.net") or host.startswith("your-site"):
            sys.exit("STOP: set JIRA_SITE_URL in .env, e.g. https://your-site.atlassian.net")
        if not all(self.auth):
            sys.exit("STOP: set JIRA_EMAIL and JIRA_API_TOKEN in .env (never in this script).")

    def _check(self, r):
        if not r.ok:
            hint = {400: "Check --project and that the space has a Task work type.",
                    401: "Check JIRA_EMAIL and JIRA_API_TOKEN.",
                    403: "Your token can't create work items or attachments in this space.",
                    404: "Check JIRA_SITE_URL and --project.",
                    413: "The plan file is too large to attach.",
                    415: "Attachment upload format rejected."}.get(r.status_code, "")
            # Error bodies can contain private data, so we don't print them.
            sys.exit(f"STOP: Jira HTTP {r.status_code}. {hint}")
        return r.json() if r.content else {}

    def call_json(self, method, path, payload=None):
        try:
            r = self.requests.request(method, f"{self.site}/rest/api/3/{path}", auth=self.auth, json=payload,
                                      headers={"Accept": "application/json", "Content-Type": "application/json"},
                                      timeout=TIMEOUT_SECONDS)
        except self.requests.RequestException as exc:
            sys.exit(f"STOP: cannot reach Jira: {exc}")
        return self._check(r)

    def verify(self):
        p = self.call_json("GET", f"project/{self.project}")
        return p.get("key"), p.get("name")

    def create(self, title, sections):
        fields = {"project": {"key": self.project}, "summary": title, "issuetype": {"name": "Task"},
                  "labels": LABELS, "description": adf(sections)}
        key = self.call_json("POST", "issue", {"fields": fields}).get("key")
        if not key:
            sys.exit("STOP: Jira did not return a key.")
        return key

    def attach(self, key, path):
        # Attachments are multipart/form-data and REQUIRE the X-Atlassian-Token: no-check header.
        try:
            with open(path, "rb") as fh:
                r = self.requests.post(f"{self.site}/rest/api/3/issue/{key}/attachments", auth=self.auth,
                                       headers={"Accept": "application/json", "X-Atlassian-Token": "no-check"},
                                       files={"file": (os.path.basename(path), fh, "text/plain")},
                                       timeout=TIMEOUT_SECONDS)
        except self.requests.RequestException as exc:
            sys.exit(f"STOP: ticket {key} was created, but the attachment failed: {exc}")
        self._check(r)


# ---------- main -----------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Post a Terraform plan to Jira as a change control ticket")
    ap.add_argument("--project", required=True, help="Jira space key, e.g. NET")
    ap.add_argument("--plan-txt", required=True, help="output of: terraform show -no-color <plan> > file.txt")
    ap.add_argument("--why", default="SEIR Foundations Week 9 — class 5 lab: subnets, IGW, NAT, and routes.",
                    help="one sentence for the WHY section")
    ap.add_argument("--env-file", help="path to the .env with your Jira settings (keep it outside Git repos)")
    ap.add_argument("--i-checked-the-account-number", action="store_true",
                    help="post even though the plan contains a 12-digit number")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="print the ticket, send nothing")
    mode.add_argument("--verify", action="store_true", help="check Jira access, send nothing")
    args = ap.parse_args()

    text = read_plan(args.plan_txt)
    if ACCOUNT_RE.search(text) and not args.i_checked_the_account_number:
        sys.exit("STOP: the plan contains a 12-digit number — possibly your AWS account number.\n"
                 "Open the .txt, check it, and only if it's safe to share re-run with --i-checked-the-account-number.")
    summary, actions = parse_plan(text)
    title, sections = build_ticket(summary, actions, os.path.basename(args.plan_txt), args.why)

    if args.dry_run:
        print(f"\nDRY RUN — would create in space {args.project}:\n\nTITLE  {title}\nLABELS {', '.join(LABELS)}\n")
        for heading, lines in sections:
            print(f"## {heading}")
            for line in lines:
                print(f"   {line}")
        print(f"\nATTACH {args.plan_txt}\n\nNothing was sent.")
        return

    jira = Jira(args.project, args.env_file)
    if args.verify:
        key, name = jira.verify()
        print(f"\nJira OK — space {key} ({name}). Nothing was sent.")
        return

    jira.verify()  # fail fast before creating anything
    key = jira.create(title, sections)
    print(f"\nCreated {key}: {title}")
    jira.attach(key, args.plan_txt)
    print(f"Attached {os.path.basename(args.plan_txt)} to {key}")
    print(f"Open: {jira.site}/browse/{key}")


if __name__ == "__main__":
    main()
```

**What to submit**

| Submission | It must show |
|------------|--------------|
| `BAM_9.4.jpg` | The ticket opened in Jira: its **key**, the `CR: Terraform plan — …` title, both **labels**, the CR headings in the description, and the **attached** `network-plan-<timestamp>.txt`. Your computer's clock must be visible |
| `change_control/network-plan-<timestamp>.txt` | The same plan text you attached, copied into your homework repo |

| Rule | Result |
|------|--------|
| The ticket was created **after** your network apply (compare the ticket's created time with `tf_network_apply.jpg`) | Partial credit at most — change control comes **before** the change |
| No plan `.txt` attached to the ticket | That ticket does not count |
| An API token, `.env` contents, or an unblurred account number appears anywhere | That screenshot does not count — and rotate your token |

---

### BAM_9.5 — An approval gate: no approval, no apply

**Submission:** `BAM_9.5.jpg` and `BAM_9.5_jira.jpg`

**Do BAM_9.4 first.** In BAM_9.4 you **posted** a change request — but nothing stopped you from applying before anyone approved it. This script is the gate. It applies a saved plan **only if**:

1. the Jira ticket is labelled `change-request`,
2. its status is **Approved**, and
3. the plan text attached to the ticket is **byte-for-byte the same plan** you're about to apply (it compares SHA-256 hashes).

Then it applies the plan and **comments on the ticket** with what was applied, when, and by whom — an audit trail.

📖 **Docs:** [Jira REST: Get issue](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-issueidorkey-get) · [Jira REST: Get attachment content](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-attachment-content-id-get) · [Jira REST: Add comment](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/#api-rest-api-3-issue-issueidorkey-comment-post) · [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply) (applying a saved plan)

**Set up:**

- In your **`SEIR-Net`** Jira space, add an **Approved** status (a new column on the board). Or use one you already have with `--approved-status "Done"` — and explain in your notes why that's a weaker gate.
- Save the script below as `tf_apply_if_approved.py` in `class5/`. It uses the same `.env` (outside every Git repo) and the same packages as `tfplan_to_jira.py`.

```python
#!/usr/bin/env python3
"""
tf_apply_if_approved.py — BAM_9.5: an approval gate between Jira and `terraform apply`.

It applies a saved Terraform plan ONLY if:
  1. the Jira ticket is labelled `change-request`,
  2. the ticket's status is your "approved" status (default: Approved), and
  3. the plan text attached to the ticket is byte-for-byte the same plan you're
     about to apply (SHA-256 of `terraform show -no-color <plan>` vs the attachment).

Then it applies the plan and comments on the ticket with what was applied and when.
If anything can't be checked, it stops ("fail closed") — it never applies on a guess.

Usage (from class5/):
  python3 tf_apply_if_approved.py --issue NET-12 --plan-file network.tfplan --env-file ~/seir/.env --check-only
  python3 tf_apply_if_approved.py --issue NET-12 --plan-file network.tfplan --env-file ~/seir/.env

Settings come from the same .env as tfplan_to_jira.py (keep it OUTSIDE every Git repo):
  JIRA_SITE_URL=https://yoursite.atlassian.net
  JIRA_EMAIL=you@example.com
  JIRA_API_TOKEN=...

Docs:
  Get issue:            https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-issueidorkey-get
  Get attachment content: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-attachment-content-id-get
  Add comment:          https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/#api-rest-api-3-issue-issueidorkey-comment-post
  terraform show:       https://developer.hashicorp.com/terraform/cli/commands/show
  terraform apply:      https://developer.hashicorp.com/terraform/cli/commands/apply
"""
import argparse
import datetime
import getpass
import hashlib
import os
import subprocess
import sys

try:
    import requests
    from dotenv import load_dotenv
except ImportError:
    sys.exit("Install the packages first:  python3 -m pip install requests python-dotenv")


def die(msg):
    sys.exit(f"STOP: {msg}")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Apply a saved Terraform plan only if its Jira CR is approved.")
    ap.add_argument("--issue", required=True, help="Jira ticket key, e.g. NET-12")
    ap.add_argument("--plan-file", required=True, help="The saved binary plan, e.g. network.tfplan")
    ap.add_argument("--approved-status", default="Approved", help='Status that means approved (default "Approved")')
    ap.add_argument("--env-file", default=None, help="Path to your .env (outside every Git repo)")
    ap.add_argument("--check-only", action="store_true", help="Run every check, but don't apply or comment")
    args = ap.parse_args()

    load_dotenv(args.env_file)
    site = (os.getenv("JIRA_SITE_URL") or "").rstrip("/")
    email = os.getenv("JIRA_EMAIL")
    token = os.getenv("JIRA_API_TOKEN")
    if not (site and email and token):
        die("JIRA_SITE_URL, JIRA_EMAIL, and JIRA_API_TOKEN must be set in your .env.")
    if not os.path.isfile(args.plan_file):
        die(f"plan file not found: {args.plan_file}")

    s = requests.Session()
    s.auth = (email, token)
    s.headers["Accept"] = "application/json"

    # ---- 1 + 2: label and status -------------------------------------------
    r = s.get(f"{site}/rest/api/3/issue/{args.issue}",
              params={"fields": "status,labels,attachment,summary"}, timeout=30)
    if r.status_code != 200:
        die(f"couldn't read {args.issue} (HTTP {r.status_code}). Check the key, site URL, and token.")
    fields = r.json()["fields"]
    status = fields["status"]["name"]
    labels = fields.get("labels", [])
    print(f"Ticket   : {args.issue} — {fields.get('summary', '')}")
    print(f"Status   : {status}")
    print(f"Labels   : {', '.join(labels) or '(none)'}")

    if "change-request" not in labels:
        die("this ticket isn't labelled change-request. Is it really a change control ticket?")
    if status.casefold() != args.approved_status.casefold():
        die(f'status is "{status}", not "{args.approved_status}". No approval, no apply.')

    # ---- 3: the attached plan must be the plan we're about to apply ----------
    show = subprocess.run(["terraform", "show", "-no-color", args.plan_file],
                          capture_output=True, check=False)
    if show.returncode != 0:
        die("terraform show failed. Is this a valid saved plan, in this folder?")
    local_hash = sha256(show.stdout)
    print(f"Local plan SHA-256 : {local_hash[:16]}…")

    txts = [a for a in fields.get("attachment", []) if a.get("filename", "").endswith(".txt")]
    if not txts:
        die("no .txt plan is attached to this ticket.")

    match = None
    for a in txts:
        c = s.get(a["content"], timeout=60)   # follows Jira's redirect to the file
        if c.status_code != 200:
            die(f"couldn't download attachment {a['filename']} (HTTP {c.status_code}).")
        h = sha256(c.content)
        print(f"Attached {a['filename']:<34} SHA-256 : {h[:16]}…")
        if h == local_hash:
            match = a["filename"]
    if not match:
        die("none of the attached plans matches this plan file. "
            "The approved plan is NOT the plan you're about to apply. Re-plan and get it re-approved.")
    print(f"MATCH    : {args.plan_file} is the approved plan ({match}).")

    if args.check_only:
        print("Check only — every gate passed. Nothing applied.")
        return

    # ---- apply the exact saved plan ------------------------------------------
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    result = subprocess.run(["terraform", "apply", args.plan_file], check=False)
    outcome = "SUCCEEDED" if result.returncode == 0 else f"FAILED (exit {result.returncode})"

    # ---- leave an audit trail on the ticket ----------------------------------
    text = (f"terraform apply {args.plan_file} {outcome}. Started {started} by {getpass.getuser()}. "
            f"Plan SHA-256 {local_hash} matched attachment {match}.")
    body = {"body": {"type": "doc", "version": 1,
                     "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}]}}
    cr = s.post(f"{site}/rest/api/3/issue/{args.issue}/comment", json=body, timeout=30)
    print(f"Jira comment: {'added' if cr.status_code == 201 else f'FAILED (HTTP {cr.status_code})'}")
    print(text)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
```

**Run it** (in `class5/`, after Section 8 — so this builds the class network **again**, then you destroy it again):

```bash
whoami && date
terraform plan -out=network.tfplan
terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"
python3 tfplan_to_jira.py --project YOURKEY --plan-txt network-plan-<timestamp>.txt --env-file ~/seir/.env

# 1. Before approving: the gate must STOP
python3 tf_apply_if_approved.py --issue YOURKEY-N --plan-file network.tfplan --env-file ~/seir/.env --check-only

# 2. Move the ticket to Approved in Jira, then run the gate for real
python3 tf_apply_if_approved.py --issue YOURKEY-N --plan-file network.tfplan --env-file ~/seir/.env

# 3. Then tear it down, the same way as Section 8.5
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
```

`BAM_9.5.jpg` must show the **`STOP: status is … not "Approved"`** run, then the run with **`MATCH`** and the apply. `BAM_9.5_jira.jpg` must show the ticket in **Approved** with the script's **comment**. Blur your account number if it appears.

In `lesson4a_notes.md`, answer:

- Re-run `terraform plan -out=network.tfplan` **without** posting a new ticket, then run the gate with `--check-only`. What happens, and why is that the right behaviour?
- You approved your own ticket. On a real team, why shouldn't the person who requested a change be the one who approves it?

---

### BAM_9.6 — Variables instead of find-and-replace

**Submission:** `BAM_9.6.jpg`

In Section 10 you edited six files with find-and-replace 21 times. **Input variables** do it with one flag — and show you something important about what a variable **can't** change.

📖 **Docs:** [Input variables](https://developer.hashicorp.com/terraform/language/values/variables) · [Customize Terraform configuration with variables](https://developer.hashicorp.com/terraform/tutorials/cli/variables) · [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc)

1. Make a folder called `bam9_6_vars`. Copy files `0-Auth.tf` through `5-Route.tf` from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5) into it.
2. Add `variables.tf`:

   ```hcl
   # variables.tf — BAM_9.6: the two values that changed every run in Section 10.

   variable "vpc_name" {
     description = "Name tag for the VPC (the IGW's Name is built from it too)."
     type        = string

     validation {
       condition     = can(regex("^[a-z][a-z0-9-]{2,20}$", var.vpc_name))
       error_message = "vpc_name must be 3-21 lowercase letters, numbers, or dashes, starting with a letter."
     }
   }

   variable "second_octet" {
     description = "Second octet of the VPC CIDR: 10.<second_octet>.0.0/16. Class A only."
     type        = number

     validation {
       condition     = var.second_octet >= 100 && var.second_octet <= 254
       error_message = "second_octet must be between 100 and 254."
     }
   }
   ```

3. Point the files at the variables:
   - Every CIDR: `sed -i.bak 's/"10\.32\./"10.${var.second_octet}./' *.tf && rm -f *.bak` — then check that `grep -n second_octet *.tf` shows **7** lines (the VPC and six subnets).
   - In `1-VPC.tf`: `Name = "app1"` → `Name = var.vpc_name`
   - In `3-IGW.tf`: `Name = "app1_IG"` → `Name = "${var.vpc_name}_IG"`
   - **Leave `resource "aws_vpc" "app1"` alone.** You'll see why.
4. Run it, using your Week 7 number **+ 21** and **+ 22** (for example `201` and `202` if your VPC was `10.180.0.0/16`):

   ```bash
   whoami && date
   terraform init
   terraform validate

   # A: a bad value must be rejected before anything is built
   terraform plan -var="vpc_name=vars-a" -var="second_octet=300"

   # B: build it — 18 to add
   terraform plan -var="vpc_name=vars-a" -var="second_octet=201" -out=a.plan
   terraform apply a.plan

   # C: change the CIDR on the LIVE network — READ this plan, do NOT apply it
   terraform plan -var="vpc_name=vars-b" -var="second_octet=202"

   # D: tear down — destroy needs the same values you built with
   terraform destroy -var="vpc_name=vars-a" -var="second_octet=201"
   ```

Your screenshot must show the **validation error** from A, the **`must be replaced`** / **`forces replacement`** lines and the summary from C, and **`Destroy complete! Resources: 18 destroyed.`** from D.

In `lesson4a_notes.md`, answer:

- Why does changing `cidr_block` force the VPC to be **replaced**, while changing the `Name` tag doesn't? (Look for **forces replacement** in the plan, and at the [`aws_vpc` docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc).)
- You couldn't put a variable in `resource "aws_vpc" "app1"`. Why can't a resource's **address** be a variable? (Hint: BAM_9.1.)
- Typing `-var` twice per command gets old. What's a `.tfvars` file, and why does the class rule say **never commit one** to your public repo?

---

### BAM_9.7 — Refactor the class network into a module

**Submission:** `BAM_9.7.jpg`, `BAM_9.7_destroy.jpg`, and `bam9/bam9_7_module/` (your `.tf` files)

Companies don't copy files 1–5 into every project. They write the network **once**, as a **module**, and call it wherever it's needed. Here you'll refactor the **live** class network into a module — and prove nothing in AWS changed.

📖 **Docs:** [Modules overview](https://developer.hashicorp.com/terraform/tutorials/modules/module) · [Build and use a local module](https://developer.hashicorp.com/terraform/tutorials/modules/module-create) · [`module` block reference](https://developer.hashicorp.com/terraform/language/block/module) · [Refactoring with `moved`](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [`cidrsubnet`](https://developer.hashicorp.com/terraform/language/functions/cidrsubnet)

> 💸 The network (and its NAT gateway) stays up from step 1 to step 8. Do this in **one sitting**.

**Step 1 — Build the flat version.** Make a folder called `bam9_7_module`. Copy files `0-Auth.tf` through `5-Route.tf` from [`tf_demo/class5`](https://github.com/BalericaAI/tf_demo/tree/main/class5) into it, **unchanged**. Then: `terraform init`, `terraform plan -out=flat.plan` (**18 to add**), `terraform apply flat.plan`.

**Step 2 — Move the network into a module folder:**

```bash
mkdir -p modules/network
mv 1-VPC.tf 2-Subnets.tf 3-IGW.tf 4-NAT.tf 5-Route.tf modules/network/
```

Now only `0-Auth.tf` (the provider) is left in the **root module**.

**Step 3 — Make the module reusable.** In `modules/network/`:

| File | Change |
|------|--------|
| `1-VPC.tf` | `cidr_block = "10.32.0.0/16"` → `cidr_block = var.vpc_cidr`, and `Name = "app1"` → `Name = var.vpc_name` |
| `2-Subnets.tf` | Public CIDRs → `cidrsubnet(var.vpc_cidr, 8, 1)`, `…8, 2)`, `…8, 3)`. Private CIDRs → `cidrsubnet(var.vpc_cidr, 8, 11)`, `…8, 12)`, `…8, 13)` |
| `3-IGW.tf` | `Name = "app1_IG"` → `Name = "${var.vpc_name}_IG"` |

(`cidrsubnet("10.32.0.0/16", 8, 11)` is `10.32.11.0/24` — the same values as before. Try it in `terraform console`.)

Add three new files to `modules/network/`:

```hcl
# modules/network/versions.tf — the module says which provider it needs.
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 3.0"
    }
  }
}
```

```hcl
# modules/network/variables.tf — the module's inputs.
variable "vpc_name" {
  description = "Name tag for the VPC; the IGW's Name is built from it."
  type        = string
}

variable "vpc_cidr" {
  description = "VPC CIDR block, a /16. Subnets are carved from it with cidrsubnet()."
  type        = string
}
```

```hcl
# modules/network/outputs.tf — what the module hands back to whoever calls it.
output "vpc_id" {
  description = "ID of the VPC."
  value       = aws_vpc.app1.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs, in AZ order 1a, 1b, 1c."
  value = [
    aws_subnet.public-eu-west-1a.id,
    aws_subnet.public-eu-west-1b.id,
    aws_subnet.public-eu-west-1c.id,
  ]
}

output "private_subnet_ids" {
  description = "Private subnet IDs, in AZ order 1a, 1b, 1c."
  value = [
    aws_subnet.private-eu-west-1a.id,
    aws_subnet.private-eu-west-1b.id,
    aws_subnet.private-eu-west-1c.id,
  ]
}

output "nat_gateway_id" {
  description = "ID of the (single) NAT gateway."
  value       = aws_nat_gateway.nat.id
}
```

**Step 4 — Call the module from the root.** In `bam9_7_module/` (next to `0-Auth.tf`):

```hcl
# main.tf — the root module calls the network module once.
module "network" {
  source = "./modules/network"

  vpc_name = "app1"         # same values as the live network,
  vpc_cidr = "10.32.0.0/16" # so NOTHING in AWS should change
}
```

```hcl
# outputs.tf — pass the module's outputs through.
output "vpc_id" {
  value = module.network.vpc_id
}

output "private_subnet_ids" {
  value = module.network.private_subnet_ids
}
```

**Step 5 — Plan it *without* moved blocks.** 🧭 You added a module, so you're back at **I**: run `terraform init`, then `terraform plan`. **Read it — don't apply it.** It wants to **destroy 18 and create 18**: every resource has a new address (`module.network.…`), so Terraform thinks they're all new.

**Step 6 — Add `moved.tf`** in the root, with one `moved` block per resource:

```hcl
# moved.tf — BAM_9.7: tell Terraform these 18 resources MOVED into the module.
# Without this file, the plan would destroy all 18 and create 18 new ones.
# Docs: https://developer.hashicorp.com/terraform/language/modules/develop/refactoring

moved {
  from = aws_vpc.app1
  to   = module.network.aws_vpc.app1
}

moved {
  from = aws_subnet.public-eu-west-1a
  to   = module.network.aws_subnet.public-eu-west-1a
}

moved {
  from = aws_subnet.public-eu-west-1b
  to   = module.network.aws_subnet.public-eu-west-1b
}

moved {
  from = aws_subnet.public-eu-west-1c
  to   = module.network.aws_subnet.public-eu-west-1c
}

moved {
  from = aws_subnet.private-eu-west-1a
  to   = module.network.aws_subnet.private-eu-west-1a
}

moved {
  from = aws_subnet.private-eu-west-1b
  to   = module.network.aws_subnet.private-eu-west-1b
}

moved {
  from = aws_subnet.private-eu-west-1c
  to   = module.network.aws_subnet.private-eu-west-1c
}

moved {
  from = aws_internet_gateway.igw
  to   = module.network.aws_internet_gateway.igw
}

moved {
  from = aws_eip.nat
  to   = module.network.aws_eip.nat
}

moved {
  from = aws_nat_gateway.nat
  to   = module.network.aws_nat_gateway.nat
}

moved {
  from = aws_route_table.private
  to   = module.network.aws_route_table.private
}

moved {
  from = aws_route_table.public
  to   = module.network.aws_route_table.public
}

moved {
  from = aws_route_table_association.private-eu-west-1a
  to   = module.network.aws_route_table_association.private-eu-west-1a
}

moved {
  from = aws_route_table_association.private-eu-west-1b
  to   = module.network.aws_route_table_association.private-eu-west-1b
}

moved {
  from = aws_route_table_association.private-eu-west-1c
  to   = module.network.aws_route_table_association.private-eu-west-1c
}

moved {
  from = aws_route_table_association.public-eu-west-1a
  to   = module.network.aws_route_table_association.public-eu-west-1a
}

moved {
  from = aws_route_table_association.public-eu-west-1b
  to   = module.network.aws_route_table_association.public-eu-west-1b
}

moved {
  from = aws_route_table_association.public-eu-west-1c
  to   = module.network.aws_route_table_association.public-eu-west-1c
}
```

**Step 7 — Plan again, and apply.**

```bash
whoami && date
terraform plan -out=refactor.plan
terraform apply refactor.plan
terraform state list
```

The plan must show **18 lines like `aws_vpc.app1 has moved to module.network.aws_vpc.app1`** and **`Plan: 0 to add, 0 to change, 0 to destroy.`** If it shows **anything** to add, change, or destroy, a value in step 3 doesn't match — **don't apply**; fix it and plan again. After applying, `state list` shows all 18 resources under `module.network.`.

**Step 8 — Destroy:** `terraform destroy` → **18 destroyed**. `terraform state list` must be empty.

`BAM_9.7.jpg` must show the step 7 plan (some `has moved to` lines and the **`0 to add, 0 to change, 0 to destroy`** summary) and the `state list` with `module.network.` addresses. `BAM_9.7_destroy.jpg` must show `whoami && date` and **`Destroy complete! Resources: 18 destroyed.`**

Copy your `.tf` files (root and `modules/network/`) into `bam9/bam9_7_module/` in your homework repo — **no state, no `.terraform/`**.

In `lesson4a_notes.md`, answer:

- In step 5, what would have happened to a server running in one of those subnets if you'd applied that plan?
- **Before step 8** (or in a fresh folder), add a second module call — `module "network_stage"` with `vpc_name = "stage"` and your Week 7 number + 23 as the CIDR — and run `terraform plan` **only**. How many resources would it add? Delete the block again. In 3+ sentences, explain how this answers **quiz question 10** (dev, staging, and prod without copy-paste), and where each environment's **state** should live (Deep dive Topic 8).

---

| Item | Requirement | Due | Screenshot(s) | Done? |
|------|-------------|-----|---------------|-------|
| BAM_9.1 | `moved` block: `1 to destroy` → `0 to destroy`, then destroyed | Dec 22 | `BAM_9.1.jpg` | Yes / No |
| BAM_9.2 | One NAT per AZ: 24 added, Resource map with 3 NATs, 24 destroyed, cost math in notes | Dec 22 | `BAM_9.2.jpg`, `BAM_9.2_destroy.jpg` | Yes / No |
| BAM_9.3 | `run_lab.sh` commented, plus your `run_log.md` feature; used for 3+ runs | Dec 22 | `BAM_9.3.jpg` | Yes / No |
| BAM_9.4 | Network plan posted to Jira with `tfplan_to_jira.py` **before** applying it; plan `.txt` attached | Dec 22 | `BAM_9.4.jpg` | Yes / No |
| BAM_9.5 | Gate stopped before approval, applied after, Jira comment added, network destroyed | Dec 22 | `BAM_9.5.jpg`, `BAM_9.5_jira.jpg` | Yes / No |
| BAM_9.6 | Validation error, replacement plan read (not applied), 18 destroyed | Dec 22 | `BAM_9.6.jpg` | Yes / No |
| BAM_9.7 | Class network refactored into a module: `0 to add, 0 to change, 0 to destroy`, then 18 destroyed | Dec 22 | `BAM_9.7.jpg`, `BAM_9.7_destroy.jpg` | Yes / No |

**Screenshot guidance:** Do not expose private keys, passwords, AWS access keys, secret keys, session tokens, Jira API tokens, `.env` contents, your AWS account number, or other secrets in any screenshot.

---

## 15. Definition of done

 

> ⚠️⚠️⚠️ **WARNING: ALL HOMEWORK MUST BE SUBMITTED — BETTER LATE THAN NEVER** ⚠️⚠️⚠️
>
> 🚨 Missing work can't be graded. **Late work still counts.** Finish every Week 7 and Week 8 item — including BAM_7.1–7.7 and BAM_8.1 — and turn it in. 🚨
>
> 📅 Everything is due **Tuesday, December 22, 2026, at 12:00 PM Eastern Time**. Past a deadline? Submit **anyway**.

 

**Required**
- [ ] I watched Maarek SAA **Section 12 (Amazon S3 Introduction)** and **Section 13 (Advanced Amazon S3)**, **completed both section quizzes**, and uploaded `Maarek_Section12_quiz.jpg` and `Maarek_Section13_quiz.jpg`, each showing the score and my computer's clock.
- [ ] I completed the Udemy **Terraform certification course, Sections 3–4**, and the **AWS Terraform course, Section 2 (videos 10–16) and Section 3**, and uploaded both screenshots with every assigned lecture checked off.
- [ ] I watched every required video in **Section 4.2** — including **all three Anton Putra videos** — and read the Terraform docs pages in **Section 4.3**. (No evidence needed.)
- [ ] I watched or read at least **half** of the deep-dive content (Section 13), which the BAM work assumes.
- [ ] Week 7: either my README **links** my already-submitted Week 7 folder, or every box in the **Week 7 Definition of done** is checked — required items **and** BAM_7.1–7.7.
- [ ] My BAM_7.5 teardown ticket's due date is **December 22, 2026**.
- [ ] I ran the Terraform prerequisite script, fixed my machine using the **class 8 install document** (or asked the admins for it), and uploaded `tf_prereq_check.jpg` with **every check passing** and my account number blurred.
- [ ] For Section 7, my `class5` folder held **only** `0-Auth.tf` and `1-VPC.tf` (no old `A-backend.tf`, no later files).
- [ ] `terraform plan` showed **1 to add** (or **No changes** if I built it in class), and I **read the plan** before typing `yes`.
- [ ] I uploaded `tf_apply.jpg` (apply result, `state list` with `aws_vpc.app1`, and `state show` with the VPC ID and `10.32.0.0/16`) and `tf_vpc_console.jpg` (`app1` in `eu-west-1` with its tags). The VPC IDs match.
- [ ] **Section 8:** I added `outputs.tf`, bootstrapped my S3 bucket (**5 added**), migrated my state with `init -migrate-state` (**`head-object`** succeeded and **exit code 0**), and applied files 2–5 with a saved plan (**17 added**, **18** in `state list`).
- [ ] I uploaded `tf_bootstrap.jpg`, `tf_migrate.jpg`, `tf_network_apply.jpg`, `tf_network_console.jpg`, and `tf_destroy.jpg`, with my **account number blurred** everywhere.
- [ ] I **destroyed** the class network with a reviewed destroy plan (**18 destroyed**), confirmed the **NAT gateway** and **Elastic IP** are gone, and **kept** my S3 state bucket.
- [ ] `lesson4a_notes.md` has a **Remote state and the network** section (5+ sentences), including my answer about the single NAT gateway.
- [ ] **Section 10:** I deployed the class lab **21 times** — `run01`–`run21`, CIDRs from my Week 7 number to **+20** — with **no more than 7 runs per day**, and **destroyed** after every run. Each `runs/runNN/` folder has its Resource map screenshot and its timestamped plan `.txt` (**18 to add**).
- [ ] My README has the **21-row** run table, and `lesson4a_notes.md` has a **21 runs** section (5+ sentences).
- [ ] **Section 11:** `terraform_interview_YourNameHere.txt` answers all **12** questions in my own words, worked through with my spotter and teammates. Every answer lists **who I worked with** and **every source** (docs, videos, forum posts, AI chats), and every medium and hard answer has a docs link.
- [ ] My `lesson4a_terraform/README.md` has both evidence tables, with every line under them filled in.
- [ ] `lesson4a_notes.md` explains **What Terraform did** in at least 5 sentences, plus **Mistakes I made** and **Commands I now know by heart**.
- [ ] **BAM_8.1:** I built my own VPC (my Week 7 `10.1YY.0.0/16` CIDR) in a **separate** `bam8_mine` folder, checked it with `state show`, and **destroyed** it. `BAM_8.1.jpg` shows `Destroy complete! Resources: 1 destroyed.` and an empty `state list`.
- [ ] After BAM_8.1, the console in `eu-west-1` shows the class `app1` VPC and **no** `bam8-…` VPC.
- [ ] `lesson4a_notes.md` has a **My own VPC (BAM_8.1)** section with my practice VPC's ID, CIDR, and answers.
- [ ] No `terraform.tfstate`, `.terraform/`, `.tfvars`, `*.tfplan`, or state-backup file is in my homework repo.
- [ ] I committed and pushed everything to my GitHub repository by **Tuesday, December 22, 2026, 12:00 PM Eastern Time**.

**Extra credit** (due **Tuesday, December 22, 2026, at 12:00 PM Eastern Time**)
- [ ] **BAM_9.1:** a `moved` block turned `1 to destroy` into `0 to destroy`; then I destroyed the VPC. (`BAM_9.1.jpg`)
- [ ] **BAM_9.2:** one NAT gateway per AZ — **24** added, Resource map with **3 NATs**, **24** destroyed, and my 1-vs-3 NAT cost math in my notes. (`BAM_9.2.jpg`, `BAM_9.2_destroy.jpg`)
- [ ] **BAM_9.3:** `run_lab.sh` with my own comments and my `run_log.md` feature, used for at least 3 runs. (`BAM_9.3.jpg`, `bam9/run_lab.sh`)
- [ ] **BAM_9.4:** I saved my network plan as text and posted it to Jira with `tfplan_to_jira.py` **before** applying it. `BAM_9.4.jpg` shows the ticket, its labels, the CR headings, and the attached plan; the `.txt` is in `change_control/`.
- [ ] **BAM_9.5:** the approval gate **stopped** before approval, **applied** after, and commented on the ticket; then I destroyed the network. (`BAM_9.5.jpg`, `BAM_9.5_jira.jpg`)
- [ ] **BAM_9.6:** variables with validation — the bad value was rejected, I **read** (didn't apply) the replacement plan, and destroyed **18**. (`BAM_9.6.jpg`)
- [ ] **BAM_9.7:** I refactored the live class network into `modules/network` with **`0 to add, 0 to change, 0 to destroy`**, then destroyed **18**. (`BAM_9.7.jpg`, `BAM_9.7_destroy.jpg`, `bam9/bam9_7_module/`)
- [ ] Every BAM folder's `terraform state list` is empty, and no NAT gateway or Elastic IP is left in `eu-west-1`.
- [ ] `bam9/` in my homework repo holds `.tf` files and scripts only — no state, `.terraform/`, `.tfvars`, or plan files — and no secret appears in any screenshot.

> **Chewbacca's final assessment:** RRRRAAAWWWRRR! Weeks 7 and 8 are closed out, your state lives safely in S3, and your network grew from one VPC to eighteen resources. You built and destroyed that network 21 times until IPAD was muscle memory, and you can explain it in an interview. Write it, plan it, read the plan, apply it — and when it's time, destroy it in the right folder. That's the whole game. Next: the same network, written once as a **module**, deployed anywhere.
