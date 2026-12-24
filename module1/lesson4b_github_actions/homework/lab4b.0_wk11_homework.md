# SEIR Foundations — Module 1, Lesson 4B Homework

## Push the Code, Let the Robot Build

**Course:** SEIR Foundations  
**Lesson:** Module 1 / Lesson 4B — GitHub Actions with Terraform (Week 11)  
**Difficulty:** Beginner  
**Format:** Homework done **with your spotter or group** (catch up on Weeks 7–9, build an S3 website, then run the pipeline 7 times) + optional "Be A Man" extra credit (BAM_11.1–11.11)  
**Homework deadline:** **Tuesday, January 5, 2027, at 12:00 PM Eastern Time** (11:00 AM Central / 9:00 AM Pacific / 5:00 PM London)  
**Submission methods:** Send to Theo via FB DM or email  
**Reference courses:** Udemy — Stéphane Maarek's AWS Certified Solutions Architect – Associate, [HashiCorp Certified Terraform Associate 004 Exam Prep Course](https://www.udemy.com/course/hashicorp-certified-terraform-associate-004/), and [Terraform on AWS with SRE & IaC DevOps](https://www.udemy.com/course/terraform-on-aws-with-sre-iac-devops-real-world-demos/)  
**Class lesson:** [Lesson 4B: GitHub Actions with Terraform](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4b_github_actions/README.md)  
**Practice repo:** [aaron-dm-mcdonald/actions-practice](https://github.com/aaron-dm-mcdonald/actions-practice)  
**Earlier homework:** [Week 7](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md) · [Week 8](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk8_homework.md) · [Week 9](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk9_homework.md)

> **Chewbacca's message:** RRRRAAAWWWRRR! In Week 9 you typed `apply` 21 times. This week you never type it. You push code, a robot reads it, checks it, and builds it. Your job is to set up the robot seven times, to read its instructions like plain English, and to know exactly why it stopped when it stops. And nobody does it alone.

> 🎄 **Happy holidays from SEIR Foundations!** These national holidays fall during this homework:
>
> | Greeting | Date | Where |
> |----------|------|-------|
> | **Merry Christmas!** / **Feliz Natal!** | Friday, December 25 | 🇺🇸 USA · 🇬🇧 UK · 🇨🇦 Canada · 🇧🇷 Brazil · 🇦🇺 Australia |
> | **Happy Boxing Day!** | Saturday, December 26. The UK and Australia also get **Monday, December 28** off | 🇬🇧 UK · 🇨🇦 Canada · 🇦🇺 Australia |
> | **Happy New Year!** / **Feliz Ano Novo!** / **あけましておめでとう!** | Friday, January 1. Scotland also gets **Monday, January 4** off | 🇺🇸 USA · 🇬🇧 UK · 🇨🇦 Canada · 🇧🇷 Brazil · 🇯🇵 Japan · 🇦🇺 Australia |
>
> Rest, eat, and call your people. Then call your spotter.

---

## 1. Purpose

In class, most of you got through the **full pipeline**: a push to `main` ran `terraform apply`, and a manual workflow ran `terraform destroy`. This week you do it again without the class beside you, until taking a repo and shipping it from your own account feels routine.

This week you will:

- **Watch** Maarek SAA **Section 8** and **Section 11**, and complete both section quizzes.
- **Write and run** all the code in the **Terraform cert** course (**Sections 5–6**) and the **AWS Terraform** course (**Section 4**).
- **Finish** anything still missing from Weeks 7, 8, and 9.
- **Host** a static website on S3 with Terraform, from your own machine (Section 7).
- **Run** the full pipeline **7 times**, each in a **brand-new GitHub repo**. **Your spotter checks at least one of them.**
- **Answer** 12 CI/CD interview questions **out loud with your group**, then in writing.
- **Log** your work with your spotter and your group.
- **Read** the vocabulary (Section 5) and how to read a workflow file (Section 8). Nothing to turn in.
- **(Optional)** Take on eleven extra-credit BAMs, from quick YAML drills to a Slack approval gate.

**Why this matters:** almost no company lets engineers run `terraform apply` from a laptop. They push to Git and a pipeline does the work. Knowing how to build that pipeline, and how to read it when it fails, is the daily job.

 

> ⚠️⚠️⚠️ **WARNING: THREE WAYS TO FAIL THIS WEEK AUTOMATICALLY** ⚠️⚠️⚠️
>
> 🚨 **1. Using a single repo for more than one run.** 🚨
>
> 🚨 **2. Not working with your spotter or group to get the homework done.** 🚨 (Reached out and got no reply? See Section 11.)
>
> 🚨 **3. Submitting your repo without `spotter_YourNameHere.txt`.** 🚨
>
> 📅 Seven runs means **seven new repos** (Section 9.1). Contact your spotter and your group **today**, because they have holiday plans too (Section 11).

 

> ⚠️⚠️⚠️ **WARNING: ALL HOMEWORK MUST BE SUBMITTED — BETTER LATE THAN NEVER** ⚠️⚠️⚠️
>
> 🚨 Missing work can't be graded. **Late work still counts.** If anything from Weeks 7–9 is unfinished, finish it and turn it in. 🚨
>
> 📅 Everything is due **Tuesday, January 5, 2027, at 12:00 PM Eastern Time**. You have the extra week because of the holidays, not so you can wait. Start by **Tuesday, December 29** at the latest.

 

> 🤝 **NEW, STARTING THIS WEEK AND EVERY WEEK FROM NOW ON**
>
> One deliverable is **limited by your spotter**, and one is **limited by your group**. You only get credit for the part they took part in.
>
> | This week | Limited by | How it works |
> |-----------|------------|--------------|
> | **The 7 pipeline runs** (Section 9) | Your **spotter** | **One** checked run unlocks credit for **all seven**. After you push, your spotter screenshots your commit history and initials it. No spotter check, no credit for any of the runs (reached out and got no reply? See Section 11) |
> | **The interview quiz** (Section 10) | Your **group** | A question counts only if **someone from your group** worked through it with you, out loud |
>
> **Armageddon is coming.** You'll each submit your **own** work, but it's a **team fight**. Nobody gets through it alone, and the people who try will flounder. Build the habit now.

 

---

## 2. The big picture

### 2.1 What this week is worth to a company

| What you did this week | What the company gets | How it sounds in an interview |
|------------------------|-----------------------|-------------------------------|
| Deployed by pushing to `main` | **One way to change infrastructure**, with a record of who changed what and when | "Git is our source of truth. If it isn't in `main`, it isn't in AWS." |
| Passed a saved plan from one job to the next | **What was reviewed is what gets built** | "Apply runs the saved plan, so nothing slips in between review and deploy." |
| Took someone else's repo and made it yours, 7 times | **New projects start in an hour**, not a week | "I can take a working pipeline, point it at our account, and ship." |
| Read the logs whenever a run went red | **Short outages.** Someone can find the failing step fast | "I start with the first red step, not the last one." |
| Had your spotter check a run | **A second pair of eyes** on a change, which is what a code review is | "I ask for reviews on my work, and I review other people's." |
| Put a guard in front of `destroy` | **Fewer disasters** | "Destroy is manual, confirmed, and separate from deploy." |

### 2.2 Talk about it like a 99th-percentile engineer

❌ "I know GitHub Actions."

✅ "I built a two-job Terraform pipeline in GitHub Actions. The first job checks formatting, validates, and saves a plan. The second runs on a fresh runner, downloads that plan, and applies exactly that. State is in S3 with locking, because runners are thrown away after every job. Destroy is a separate manual workflow. The weak spot is that it logs in to AWS with a stored access key. I'd replace that with OIDC so credentials expire on their own. The trade-off is more IAM setup up front."

That answer covers **architecture** (two jobs, saved plan), **operations** (state, locking, a separate destroy), and **one known weakness with its trade-off**.

### 2.3 Where this goes at work

1. An engineer changes a `.tf` file and pushes it. ← **you are here**
2. A pipeline checks the format, validates, and plans. ← **you are here**
3. A teammate reviews it. ← **your spotter, this week.** BAM_11.5 and BAM_11.8 automate it
4. Someone approves it. ← **BAM_11.4 and BAM_11.6**
5. The pipeline applies the approved plan. ← **you are here**

### 2.4 Watch

| Watch | Length | Why |
|-------|--------|-----|
| TechWorld with Nana — [If I would start DevOps from 0: How would I start and what would I learn](https://youtu.be/Cpy20DnIDTI) | under 30 min | Seen it already? Watch the CI/CD part again. It means more now |

**Think about:** in Week 9, *you* were the pipeline. Which step did you skip or rush at least once? Could this week's pipeline skip it?

---

## 3. Folder structure (required)

Same homework repo and format as previous weeks. See [Aaron's example HW Repo](https://github.com/aaron-dm-mcdonald/seir-foundations-homework). Your seven run repos are **separate** repos. Only the evidence goes here.

```
seir-foundations-homework/
└── module1/
    ├── lesson4_vpc/                                 (Week 7, complete)
    ├── lesson4a_terraform/                          (Weeks 8 and 9, complete)
    └── lesson4b_github_actions/                     (Week 11, new)
        ├── README.md                                (your evidence tables: Sections 9.5 and 12)
        ├── cicd_interview_YourNameHere.txt          (Section 10, limited by your group)
        ├── spotter_YourNameHere.txt                 (Section 11)
        ├── lesson4b_notes.md                        (Section 7 answers, plus any BAM answers)
        ├── runs/                                    (Section 9: 7 folders, limited by your spotter)
        │   ├── run01/
        │   │   ├── run01_commits.jpg
        │   │   ├── run01_pipeline.jpg
        │   │   ├── run01_vpc.jpg
        │   │   ├── run01_destroy.jpg
        │   │   └── run01_spotter.jpg                (at least one run needs this)
        │   ├── run02/
        │   ├── …
        │   └── run07/
        ├── s3-static-site/                          (Section 7: your .tf and website files)
        ├── udemy/                                   (Section 4.1: code you typed)
        │   ├── tf_cert/
        │   └── aws_tf/
        ├── screenshots/
        │   ├── Maarek_Section8_quiz.jpg
        │   ├── Maarek_Section11_quiz.jpg
        │   ├── Udemy_TFCert_Sections5-6.jpg
        │   ├── Udemy_TFCert_run.jpg
        │   ├── Udemy_AWSTF_Section4.jpg
        │   ├── Udemy_AWSTF_run.jpg
        │   ├── s3_site_apply.jpg
        │   ├── s3_site_live.jpg
        │   ├── s3_site_error.jpg
        │   ├── s3_site_destroy.jpg
        │   └── spotter_outreach.jpg                 (only if nobody replied to you)
        │
        ├── food.yml                                 (extra credit: BAM_11.9)
        ├── drills_YourNameHere.md                   (extra credit: BAM_11.10 and 11.11)
        └── bam11/                                   (extra credit)
            ├── (code you wrote)
            └── screenshots/                         (every BAM screenshot goes here)
```

Use these file names exactly — they are how your work gets checked.

> 🔒 Your homework repo is **public**. Never put AWS access keys, state files, saved plans, `.terraform/`, `.tfvars`, or `.env` files in it. **Blur your 12-digit AWS account number** in every screenshot. Your Week 9 bucket name contains it.

---

## 4. Required — Reading and videos

### 4.1 Udemy

#### Maarek SAA: Sections 8 and 11

**Submissions:** `Maarek_Section8_quiz.jpg` and `Maarek_Section11_quiz.jpg`

> 🆕 **Neither section has been assigned before.** Both are new this week.

| Assigned in | Maarek sections |
|-------------|-----------------|
| Lab 0.5 | 3, 5, 6 |
| Week 3 | 21, 23, 25 |
| Week 7 | 27 |
| Week 9 | 12, 13 |
| **Week 11 (now)** | **8** — High Availability and Scalability: ELB & ASG<br>**11** — Classic Solutions Architecture Discussions |

(Udemy sometimes renumbers sections. If a number and title don't match, go by the **title**.)

Watch each section, then take its **section quiz**. You have to **complete** the quiz, not pass it. Each screenshot must show:

1. The **completed quiz** for that section: the results page with your **score**.
2. Your **computer's clock with the date** in the same image.

**Why these two:** Section 8 is what goes *inside* the network you've been building, and files 8–10 in `tf_demo/class5` build it with Terraform. Section 11 shows how an architect improves a design one problem at a time, which is what Section 2.2 asks you to do out loud.

#### Terraform courses: write the code, don't just watch

These pick up where Week 9 stopped. They take about **2 hours** to watch, plus the time to write the code.

| Course | What to complete | Length |
|--------|------------------|--------|
| **Terraform cert:** [HashiCorp Certified Terraform Associate 004 Exam Prep Course](https://www.udemy.com/course/hashicorp-certified-terraform-associate-004/) | **Section 5** — Terraform CLI<br>**Section 6** — Terraform File Structure and Organization | ~46 min<br>~11 min |
| **AWS Terraform:** [Terraform on AWS with SRE & IaC DevOps](https://www.udemy.com/course/terraform-on-aws-with-sre-iac-devops-real-world-demos/) | **Section 4** — Terraform Input Variables, Datasources and Output Values | ~53 min |

> ⌨️ **Write and run ALL the code used. Do not just watch.** Pause the video, type it yourself, run it, and then press play. Copying the instructor's repo doesn't count as writing it.

**Submissions**

| File or folder | It must show |
|----------------|--------------|
| `Udemy_TFCert_Sections5-6.jpg` | The course content list with **every lecture in Sections 5 and 6 checked off**, and your clock with the date |
| `Udemy_AWSTF_Section4.jpg` | The course content list with **every lecture in Section 4 checked off**, and your clock with the date |
| `udemy/tf_cert/` | The code **you** typed for Sections 5–6 |
| `udemy/aws_tf/` | The code **you** typed for Section 4 |
| `Udemy_TFCert_run.jpg` and `Udemy_AWSTF_run.jpg` | One screenshot per course of your code **running** in your terminal: `whoami && date`, the command, and its output |

- **Destroy everything you build**, and check the console afterward. The AWS course can create EC2 instances, and those cost money while they run.
- Never commit `.terraform/`, state files, `.tfvars`, or keys. If a lesson uses a `.tfvars` file, keep it on your machine.

### 4.2 Videos

| Watch | Length | Why |
|-------|--------|-----|
| TechWorld with Nana — [What is DevOps? REALLY understand it \| DevOps vs SRE](https://www.youtube.com/watch?v=0yWAtQ6wYNM) | ⚠️ **~36 min** | Why pipelines exist at all: the gap between writing code and running it |
| Fireship — [DevOps CI/CD Explained in 100 Seconds](https://youtu.be/scEDHsr3APg) | ~2 min | The whole idea, fast. Start here |
| Fireship — [5 Ways to DevOps-ify your App: GitHub Actions Tutorial](https://youtu.be/eB0nUzAI7M8) | ~12 min | Events, jobs, and steps in five small examples |
| TechWorld with Nana — [GitHub Actions Tutorial: Basic Concepts and CI/CD Pipeline with Docker](https://www.youtube.com/watch?v=R8_veQiYBjI) | ⚠️ **~33 min** | What GitHub does with your YAML, step by step |
| Anton Putra — [Build a Docker Image and Publish It to AWS ECR using GitHub Actions](https://youtu.be/Hv5UcBYseus) | ~14 min | An AWS pipeline with an IAM user and secrets, the same login method you use this week |
| Anton Putra — [Build Secure AWS EKS CI/CD Pipeline with ArgoCD & GitHub Actions](https://youtu.be/KOE_6QYQqA4) | ~26 min | Where this is heading. Focus on the **GitHub & AWS Authentication** chapter. The Kubernetes parts come later in your career |

**Anton Putra's videos are required viewing for this class** — his content is the gold standard.

**No evidence is needed for videos.** The required homework **assumes you've watched every required video** above.

### 4.3 Documentation

| Read | Look for | Where you use it |
|------|----------|------------------|
| [GitHub Actions documentation home](https://docs.github.com/en/actions) | Bookmark it. Every GitHub link in this posting lives under it | Everywhere |
| [Understanding GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions) | Workflow, event, job, step, runner | Everywhere |
| [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) | `on`, `name`, `jobs.<job_id>.name`, `needs` | Sections 8 and 9 |
| [Using secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) | Where secrets live and who can read them | Section 9.3 |
| [Using workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) | Finding the failed step | Whenever a run goes red |
| [Running Terraform in automation](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform) | `-input=false`, `-out`, `TF_IN_AUTOMATION` | Both workflow files |
| [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) and [state locking](https://developer.hashicorp.com/terraform/language/state/locking) | `key`, `use_lockfile` | `main.tf` |
| [`aws_vpc`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc) | `cidr_block`, `tags` | `main.tf` |

> 📖 **Version note:** Aaron's `main.tf` uses AWS provider **`~> 6.0`**. The Week 9 class files use `~> 3.0`. The registry opens on the latest version, so use its version dropdown when you work on the class files (BAM_11.1).

---

## 5. Know the words, know the tools (no submission)

### 5.1 Common GitHub Actions terms

These come up in class, in the docs, and in interviews. The left column links to the docs.

| Term | What it means | In your pipeline |
|------|---------------|------------------|
| [**Workflow**](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows) | An automated process, written in one YAML file | `terraform-apply.yml` |
| [**Event**](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) (trigger) | The thing that starts a workflow | A push, or the **Run workflow** button |
| **Commit** | A saved set of changes, with a message and an ID (the **SHA**) | "run01: S3 backend and stage names" |
| **Push** | Sending your commits to GitHub | Starts the deploy |
| **Branch** | A separate line of commits in the same repo | Only `main` deploys |
| **Pull request** | A request to merge one branch into another, with a review | BAM_11.8 |
| [**Job**](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs) | A group of steps that run on one machine. Other tools say **stage** | `plan`, `apply`, `destroy` |
| [**Step**](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/add-scripts) | One task in a job: a command (`run`) or an action (`uses`) | Terraform Init |
| [**Action**](https://docs.github.com/en/actions/concepts/workflows-and-actions/custom-actions) | A ready-made step that someone published | `actions/checkout@v7` |
| [**Runner**](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) | The machine that runs a job. GitHub's are new for each job, then deleted | Each job gets its own |
| [**OS and labels**](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) | A **label** is the tag that picks a runner. For GitHub's runners, it names the operating system | `runs-on: ubuntu-24.04` |
| **Build** | Turning source code into something you can run or ship. People also say "the build" for any pipeline run | Terraform has no real build. Your **plan** plays that part |
| [**Artifact**](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) | A file that one job saves and another job (or you) can download | `terraform-plan` |
| [**Secret**](https://docs.github.com/en/actions/concepts/security/secrets) | An encrypted value. GitHub hides it in logs | Your AWS keys |
| [**Variable**](https://docs.github.com/en/actions/concepts/workflows-and-actions/variables) | A plain setting that isn't sensitive | BAM_11.5 and BAM_11.6 |
| [**Expression**](https://docs.github.com/en/actions/concepts/workflows-and-actions/expressions) and [**context**](https://docs.github.com/en/actions/concepts/workflows-and-actions/contexts) | `${{ … }}` means "fill this in when it runs". The context is where the value comes from | `${{ secrets.AWS_ACCESS_KEY_ID }}` |
| [**Environment**](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) | A deployment target with its own rules, such as an approval | BAM_11.4 |

Git words you don't know yet? Try the [GitHub glossary](https://docs.github.com/en/get-started/learning-about-github/github-glossary).

### 5.2 GitHub Actions and the other CI/CD tools

They all do the same job: **something changes, so a machine runs your steps**. What differs is where the file lives, who looks after the machines, and what the parts are called.

| Tool | Pipeline file | Order of the parts | Who runs the machines | Known for |
|------|---------------|--------------------|-----------------------|-----------|
| **GitHub Actions** | Any `.yml` file in `.github/workflows/` | Workflow → job → step | GitHub, or your own | Built into GitHub. A big marketplace of ready-made actions |
| **Jenkins** | `Jenkinsfile`, written in Groovy | Pipeline → stage → step | **You do**: a controller and its agents | Free, open source, and very flexible through plugins. You patch and maintain the server |
| **GitLab CI/CD** | `.gitlab-ci.yml` | Pipeline → stage → job → script | GitLab, or your own | One platform for code, pipelines, and security. Stages run in order by default |
| **Bitbucket Pipelines** | `bitbucket-pipelines.yml` | Pipeline → step | Atlassian, or your own | Simple, and close to Jira |
| **Azure DevOps Pipelines** | `azure-pipelines.yml` | Pipeline → stage → job → step | Microsoft, or your own **agents** | Common in Microsoft shops. Strong approvals and environments |

**Three differences to remember for an interview:**

1. **GitHub Actions jobs run at the same time** unless you add `needs`. GitLab stages run one after another by default.
2. **With Jenkins, the server is your problem.** With the others, you can let the vendor run it.
3. **The ideas carry over.** Learn one well, and the next one is mostly new spelling. GitHub's guides show the same pipeline side by side: [from Jenkins](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-jenkins), [from GitLab](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-gitlab-cicd), and [from Azure Pipelines](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines).

**Think about:** a bank keeps its code on its own servers and can't send it to the internet. Which of these tools could it use?

---

## 6. Required — Finish Weeks 7, 8, and 9

Anything still missing from these weeks is part of this week's homework. Follow each original posting for steps and screenshot rules. They haven't changed.

| Week | What must be complete | Where to check |
|------|-----------------------|----------------|
| 7 | Every required item **and BAM_7.1–7.7** | [Week 7 posting](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4_vpc/homework/lab4.0_wk7_homework.md), Definition of done |
| 8 | The prerequisite check and the `app1` build | [Week 8 posting](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk8_homework.md), Definition of done |
| 9 | Every required item, including the **21 runs**, the interview quiz, and **BAM_8.1** | [Week 9 posting](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk9_homework.md), Definition of done |

- **BAM_9.1–9.7 are still extra credit.** You can still turn them in.
- Still owe **BAM_7.5** (the teardown ticket)? Set its due date to **January 5, 2027**.
- The Week 9 limit of **7 runs a day** still applies to the 21 runs.
- **You need Week 9's S3 state bucket for this week.** If you never built it, do Section 8.2 of the Week 9 posting first.

> 🔗 **Already finished?** Don't repost anything. Link your `lesson4_vpc/` and `lesson4a_terraform/` folders in this week's README.

> 🧭 **Short on time? Do things in this order:** the **7 runs**, then the **quiz with your group**, then the **S3 website**, then Udemy, then catch-up from oldest to newest. The first two need other people, so they can't wait until Monday night.

In your README, list every item you finished this week. If something is still missing, say so. Late is fine. Hiding it isn't.

---

## 7. Required — Host a website on S3 with Terraform (no pipeline)

**Submission:** four screenshots in `screenshots/`, your code in `s3-static-site/`, and four answers in `lesson4b_notes.md`

This one runs from **your own machine**, like Week 9. There's no pipeline and no new GitHub repo, so you can do it any time this week.

Aaron wrote this lab. You take the static website that Maarek builds by clicking, and build it with **Terraform only**. One `apply` gives you a working site and its URL. One `destroy` removes everything.

**Lab instructions:** [S3 Static Site Lab](https://github.com/aaron-dm-mcdonald/class8-notes/tree/main/terraform/s3-static-site-resources). Read the whole README before you start. It has the requirements, the website files, the hints, and the bonus challenges.

📖 **Docs:** [`aws_s3_bucket`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket) · [`aws_s3_bucket_website_configuration`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_website_configuration) · [`aws_s3_bucket_public_access_block`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_public_access_block) · [`aws_s3_object`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_object) · [Terraform style guide](https://developer.hashicorp.com/terraform/language/style)

> 🧠 **Try this one without AI.** Aaron asks for that, and so do we. Every answer is in the docs. You can work with your group, but **write your own code**, and be ready to explain every line.

### 7.1 Before you start

- Make a **new folder** with its own state. Reuse your Week 9 bucket for the backend, with the key `wk11/s3-site/terraform.tfstate`.
- **Two regions again:** the website goes in **`us-west-2`**, as the lab says. The `region` in your **backend** block stays `eu-west-1`, where your state bucket is.
- The lab tells you to copy Aaron's `.gitignore`. It's in his [`terraform-prereqs`](https://github.com/aaron-dm-mcdonald/class8-notes/blob/main/terraform/terraform-prereqs/.gitignore) folder.
- Add `Owner = "Chewbacca"` to your provider's `default_tags`.
- Don't put your AWS account number in the website bucket's name. The name is part of a public URL.

> 💡 Aaron's `iam.tf` is **unfinished on purpose**. Every Terraform command fails until you complete the `depends_on` line. Work out **what** the policy has to wait for, and why.

### 7.2 Build it, prove it, change it, destroy it

1. Build and test one resource at a time. When it's finished, run `terraform destroy`, then build it all again with **one** apply. If each file is its own resource, expect about **9 to add**.
2. Open the URL from your output. The site loads, with its image and styles, and the **Invert Colors** button works.
3. Add `/DOES-NOT-EXIST` to the end of the URL. You must get **Aaron's** error page, not the plain one from AWS.
4. In `index.html`, change the main header to **your name and `Week 11`**. Run `terraform plan`. It must say **`0 to add, 1 to change, 0 to destroy`**. If it says **No changes**, read the lab's note about `etag`. Apply, and refresh the page.
5. Run `terraform destroy`. It must finish with no errors.

> ⚠️ This bucket is **public on purpose**, because it's a website. Upload only the lab's files, and destroy it when you're done. Your **state** bucket must stay private.

> 🏛️ **Well-Architected check:** [SEC03-BP03 — Analyze public and cross-account access](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec03-bp03.html) says to keep public access to only the resources that need it. This bucket needs it. Which of your other buckets do?

### 7.3 What to turn in

Every screenshot shows your **computer's clock with the date**.

| Screenshot | It must show |
|------------|--------------|
| `s3_site_apply.jpg` | `whoami && date`, the single apply finishing, and the website URL as your one output |
| `s3_site_live.jpg` | The live site with **your name** in the header, and the URL in the address bar |
| `s3_site_error.jpg` | The error page, with the bad path in the address bar |
| `s3_site_destroy.jpg` | The **1 to change** plan and the finished destroy. Join two screenshots |

Copy your `.tf` files, and the website files you changed, into `s3-static-site/`. Never copy `.terraform/`, state files, or `.tfvars`.

In `lesson4b_notes.md`, answer in your own words:

- What goes wrong if the bucket policy is created **before** the public access settings change?
- What does a browser do with `index.html` if you leave out `content_type`?
- Why is the **website** endpoint different from the normal S3 address of `index.html`?
- What could you add to this bucket by hand that would make `terraform destroy` fail?

**Want more?** The lab ends with six bonus challenges. They're optional. Try the unique bucket name and the clickable URL first.

---

## 8. Read the YAML (no submission)

At work you'll inherit pipelines you didn't write. Before you change one, you need to know what it does and which lines are load-bearing. Open [`terraform-apply.yml`](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4b_github_actions/.github/workflows/terraform-apply.yml) (the class copy has comments on almost every line) and keep [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) open beside it.

### 8.1 What is this file actually doing?

Don't read it top to bottom like a story. Ask it **five questions**, in this order:

| Ask | Look at | In `terraform-apply.yml` |
|-----|---------|--------------------------|
| **1. When does it run?** | `on:` | On a push to `main`, or when someone presses the button |
| **2. What is it allowed to do?** | `permissions:` and any `secrets.` | Read this repo, and use your AWS keys |
| **3. What are the jobs, and in what order?** | The names under `jobs:`, then every `needs:` | `plan`, then `apply` |
| **4. Where does each job run?** | `runs-on:` | A new Ubuntu 24.04 machine for each |
| **5. What changes something real?** | Every `run:` and `uses:` | Only **one** step changes AWS: `terraform apply` |

Question 5 matters most. In most pipelines, nearly every step gets ready, and one or two steps **do** something. Find those first.

> 💡 **Indentation tells you who owns what.** `runs-on` sits under `plan`, so it belongs to `plan`. If a line moves two spaces, it belongs to something else.

### 8.2 Where you can change things, and where you shouldn't

🟢 **Safe to change.** Nothing else depends on these:

| What | Example |
|------|---------|
| The workflow's `name:` | `name: Deploy Infrastructure with Terraform` |
| A **job's** `name:` | `name: "Plan \| run01 \| 2026-12-26 14:05 EST"` (you do this every run) |
| A **step's** `name:` | `- name: Terraform Init` |
| Comments | `# anything after a hash` |
| `description:` on an input | The text next to the DESTROY box |
| `retention-days:` | How long GitHub keeps the plan file |

🟡 **Change with care.** These work, but they change what the pipeline does. Know why, and test it:

| What | What to know first |
|------|--------------------|
| `branches:` | This decides which pushes deploy. A typo means **nothing** runs, with no error |
| `aws-region:` | Aaron's `main.tf` sets its own region, so changing it only here won't move the VPC |
| `runs-on:` | It must be a real runner label |
| `terraform_version:` | `latest` can change under you. A fixed version can't |
| `@v7`, `@v6.3.3`, `@v4` | A new major version can behave differently. Read its release notes |

🔴 **Leave alone** unless you know exactly what depends on it:

| What | What breaks |
|------|-------------|
| **Job IDs** (`plan:`, `apply:`, `destroy:`) | `needs: plan` points at the **ID**. Rename one without the other, and the workflow is invalid |
| `needs: plan` | Without it, `apply` starts at the same time as `plan` and finds no plan file |
| `${{ secrets.… }}` | **Never** replace this with a real key. That puts the key in your Git history |
| `terraform-plan` and `tfplan` | The upload, the download, and the apply must all use the **same** names |
| The **order** of steps | Terraform can't `init` before the AWS login, or `plan` before `init` |
| `-input=false` | Without it, Terraform can sit waiting for an answer that nobody will type |
| `permissions:` | More access than the job needs is a security hole |
| The **DESTROY** check | It stops an accidental click from deleting everything. Leave it as it is, and type `DESTROY` in all caps |
| The folder `.github/workflows/` | GitHub ignores workflow files anywhere else |

### 8.3 How to add a new section safely

A workflow can't be tested by opening it. You have to **run** it. So run the new part somewhere it can't hurt anything first.

1. **Make a branch.** Your deploy only runs on `main`, so a push to another branch **doesn't touch AWS**.

   ```bash
   git switch -c yaml-test
   ```

2. **Build the new part in its own file**, not in the real one. This one runs only on your test branch:

   ```yaml
   # .github/workflows/sandbox.yml: a place to try one new idea.
   name: Sandbox

   on:
     push:
       branches:
         - yaml-test

   permissions:
     contents: read

   jobs:
     try-it:
       name: "Try the New Step"
       runs-on: ubuntu-24.04

       steps:
         - name: My New Step
           run: echo "Run ${{ github.run_number }} on branch ${{ github.ref_name }}"
   ```

3. **Start with `echo`.** Make it print what it *would* do. Swap in the real command once the output is right.
4. **Check it before you push.** Paste the file into the [actionlint playground](https://rhysd.github.io/actionlint/). It finds bad YAML and many workflow mistakes. The [GitHub Actions extension for VS Code](https://github.com/github/vscode-github-actions) helps while you type.
5. **Push the branch and read the log**, even if it's green. Did it print what you expected?
6. **Move it into the real file. One change per commit.** Run `git diff` first, and check that only the lines you meant to change have changed.
7. **Choose the right spot.** A new check, such as a scan, goes in the `plan` job **before** the plan. A new action that needs the results, such as a message, goes in its **own job** with `needs:`.
8. **Delete the sandbox file**, then merge to `main`.
9. **If it breaks `main`, undo first and investigate second:** `git revert HEAD`, then push.

> ⚠️ `workflow_dispatch` only shows its **Run workflow** button when the file is on your **default branch**. That's why the sandbox runs on a push.

### 8.4 Check yourself

Nothing to turn in. If you can answer these out loud, you're ready for the quiz. Try them with your group. Use both `terraform-apply.yml` and `terraform-destroy.yml`:

1. Answer the **five questions** from 8.1 for `terraform-destroy.yml`.
2. Explain `needs: plan` to someone who has never seen YAML.
3. Which steps appear in **both** the `plan` and `apply` jobs? Why?
4. Follow the file `tfplan` through the workflow. Which step makes it, which ones move it, and which one uses it?
5. In `run: |`, what does the `|` do?
6. Your teammate wants to rename the job `plan:` to `preview:`. Which other line has to change?
7. You want to add a step that checks Terraform files for security problems. Which job does it go in, between which two steps, and why there?
8. Name **one** line you were tempted to change and decided not to. What would have broken?

---

## 9. Required — Run the full pipeline 7 times (limited by your spotter)

**Submissions:** for **each** run `NN` (01–07), four screenshots in `runs/runNN/` — **28 screenshots** — plus **at least one** `runNN_spotter.jpg` from your spotter, and the Section 9.5 table

Doing it once is learning. Doing it seven times is **skill**. This is also a real job task: take a working repo from a teammate, point it at **your** account and **your** GitHub, and ship it.

### 9.1 What counts as one run

**One run is all eight steps, in order:**

| Step | What you do |
|------|-------------|
| 1 | Create a **new, empty** GitHub repo. The name must follow this format: **`wk11-run##-<initials>`** |
| 2 | `git clone` [**Aaron's repo**](https://github.com/aaron-dm-mcdonald/actions-practice) to an **empty folder** on your machine |
| 3 | Edit the **S3 backend** settings as needed |
| 4 | Change the git remote from **Aaron's repo to yours** |
| 5 | **Push** to your repo successfully |
| 6 | The **pipeline** runs and goes green |
| 7 | **Confirm in AWS** that the VPC was built |
| 8 | **Destroy** it successfully with the destroy workflow |

Miss a step, and the run doesn't count.

✅ `wk11-run01-ABC`, `wk11-run02-ABC` … `wk11-run07-ABC`  
❌ `run1`, `wk11-run1-ABC`, `actions-practice-2`

**🤝 At least one of your seven runs also needs your spotter's check, after step 5.** One checked run unlocks credit for all seven. Your spotter:

1. Opens your repo on GitHub and takes a **screenshot of its commit history**.
2. Writes **their initials** on the screenshot.
3. **Sends it to you**, and you submit it as `runNN_spotter.jpg`, in that run's folder.

**No call or screen share needed.** The steps are in Section 9.3, right after the push.

 

> ⚠️⚠️⚠️ **WARNING: ONE RUN = ONE NEW REPO** ⚠️⚠️⚠️
>
> 🚨 Using a **single repo for more than one run** is an **AUTOMATIC FAILURE FOR THIS WEEK.** 🚨

 

| What you did | Result |
|--------------|--------|
| ✅ A new repo **and** a new clone for every run | Correct |
| ✅ Run 3 failed, so you pushed a fix **to run 3's own repo** | Fine. It's still one run |
| ❌ Runs 1 and 2 in the same repo | **Automatic failure** |
| ❌ Renamed run 1's repo to `wk11-run02-ABC` | **Automatic failure.** It's the same repo |
| ❌ Copied run 1's folder instead of cloning again | That run doesn't count. Its history still has run 1's commits |

Your homework repo and your BAM repos aren't runs, so this rule doesn't cover them.

**Keep all seven repos until your homework is graded.** Don't delete or rename them. They're **public**, so Theo and your spotter can open them and compare them with your screenshots.

### 9.2 One-time setup

Do this once, before run 1.

1. **Create an IAM user** for the pipeline, called `github-actions-wk11`. Add it to your user group for permissions, as in the lesson, and create an access key.
2. Save the key in a **password manager**. AWS shows the secret half **once**, and you need it for every repo.
3. Find your **Week 9 S3 bucket name**. The bucket is in `eu-west-1`.

> 🔒 This access key can change your AWS account. It goes in **GitHub Secrets** and your password manager, and nowhere else: not in a `.yml` file, a `.tf` file, a screenshot, a README, or an AI prompt. **Your repos are public, and bots scan GitHub for keys. If one ever lands in a commit, delete it in IAM right away.** Deleting the commit isn't enough. Keys stored in GitHub Secrets stay hidden, even in a public repo.

> 💡 **What about your account number?** It's in your bucket name, so it shows in `main.tf`, and it can show in your logs. It isn't a password, and on its own it doesn't let anyone in, so that's OK for these runs. Still blur it in screenshots. BAM_11.4 shows how to hide it properly.

> 🏛️ **Well-Architected check:** [SEC02-BP02 — Use temporary credentials](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec02-bp02.html) says to avoid long-lived keys like this one. We use it to learn how secrets work. **BAM_11.7** replaces it.

### 9.3 The eight steps

📖 **Docs:** [Creating a new repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository) · [Using secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) · [Manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) · [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)

The examples show run 01 for a student with the initials **ABC**. Use **your** initials, and change the number every run.

**Step 1 — New empty repo.** On GitHub, create a **public** repo called `wk11-run01-ABC`. Don't add a README, `.gitignore`, or license.

Then add its secrets right away: **Settings → Secrets and variables → Actions**, and add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. Secrets belong to one repo, so every new repo starts with none. Your push in step 5 starts the pipeline, and it fails if they're missing.

**Step 2 — Clone Aaron's repo** to a new, empty folder. Do this **outside** every existing Git repo. The last part of the command names the folder, and Git creates it for you:

```bash
whoami && date
git clone https://github.com/aaron-dm-mcdonald/actions-practice.git wk11-run01-ABC
cd wk11-run01-ABC
```

**Step 3 — Edit the S3 backend.** In `main.tf`, change these three lines in the `backend "s3"` block:

| Line | Aaron's value | Change it to |
|------|---------------|--------------|
| `bucket` | `terraform-state-aaronmcd` | **Your** Week 9 bucket |
| `key` | `actions/state` | `wk11/run01/terraform.tfstate`. **A new number every run** |
| `region` | `us-east-2` | `eu-west-1`, where your bucket is |

❌ **Reusing a key is the easiest mistake here.** If run 2 still says `run01`, two repos share one state file.

> 💡 **Two regions, and that's fine.** The **state** is in `eu-west-1`, where your bucket is. The **VPC** goes to `us-east-1`, because the `provider` block says so. Leave the provider block alone.

Then **stamp the stage names** (Section 9.4) and commit:

```bash
terraform fmt
git status          # which files changed? Expect main.tf and the two .yml files
git diff            # what changed? Only the backend and the stage names
git add .
git status          # the same files, now ready to commit
git commit -m "run01: S3 backend and stage names"
```

**Step 4 — Change the remote from Aaron's repo to yours.**

```bash
git remote -v       # before: Aaron's repo
git remote set-url origin https://github.com/YourGitHubName/wk11-run01-ABC.git
git remote -v       # after: YOUR repo, on both lines
```

**Step 5 — Push.**

```bash
git push -u origin main
```

❌ `Permission denied` or `403`, with Aaron's name in the message? You skipped step 4.

Now check that your folder and GitHub agree:

```bash
whoami && date
git status
git log --oneline -5
```

✅ `git status` says `Your branch is up to date with 'origin/main'` and `nothing to commit, working tree clean`.  
✅ The top line of `git log` is your `run01: …` commit, and it has the same ID as the newest commit on GitHub.

| Command | The question it answers |
|---------|-------------------------|
| `git status` | Is anything in this folder unsaved, or not pushed yet? |
| `git log` | What has already been committed, and in what order? |

> 🤝 **SPOTTER CHECK (at least one run).** It takes about five minutes, and you don't have to be online at the same time.
>
> **You:**
>
> Send your spotter the **link to your repo**, and a screenshot of the `git status` and `git log` output above. The repo is public, so the link is all they need.
>
> **Your spotter:**
>
> 1. Opens the repo's **commit history** on GitHub.
> 2. Checks the table below, and tells you what they find.
> 3. **Screenshots the commit history**, writes **their initials** on it, and sends it to you.
>
> | Your spotter checks | It should be |
> |---------------------|--------------|
> | The **commit history** | Your `run01: …` commit is at the top, with the same ID as in your `git log` |
> | Your **`git status`** | Clean, and up to date with `origin/main` |
> | The **repo name** | `wk11-run##-<initials>` |
> | The **state key** in `main.tf` | This run's number |
> | The **stage names** in both `.yml` files | This run's number and a timestamp, with the job IDs unchanged |
> | **Secrets** | No key appears anywhere in the code |
>
> **Afterward:** both of you write it in your logs (Section 11). Then do the same check for them.
>
> You don't have to wait for your spotter to finish steps 6–8. But do this on an **early** run, so a mistake gets caught before you repeat it six times.


**Step 6 — Watch the pipeline.** Open the **Actions** tab. Both jobs must go green. In the plan job's log:

✅ `Plan: 1 to add, 0 to change, 0 to destroy.`  
❌ Anything to change or destroy means your `key` belongs to another run. If the apply job hasn't started, cancel the workflow. Then fix the key.

In the apply job's log, find the line with the new VPC's ID (`vpc-…`). You need it next.

**Step 7 — Confirm it in AWS.** In the console, switch to **`us-east-1`** and open **VPC → Your VPCs**. Find `tf-actions-vpc`. Its **VPC ID must match the log**. A green check mark says Terraform finished. The console proves what you got.

**Step 8 — Destroy it.** In the **Actions** tab, choose **Terraform Destroy → Run workflow**, type `DESTROY` in all caps, and run it.

✅ `Destroy complete! Resources: 1 destroyed.`

> ⚠️ **Don't push again after you destroy.** Every push to `main` deploys, so even fixing a comment builds the VPC again. If you do push, run the destroy workflow again.

> 🏛️ **Well-Architected check:** pushing to `main` and letting the pipeline do the rest is [OPS03-BP04 — Fully automate integration and deployment](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops03-bp04.html).

### 9.4 Stamp the stage names

Most CI/CD tools say **stage**. GitHub says **job**. Every run, change the job names so each one carries the **run number** and a **timestamp**. Then anyone looking at the Actions page knows exactly what they're seeing.

1. Get a timestamp:

   ```bash
   date "+%Y-%m-%d %H:%M %Z"
   ```

2. Put it in **three** places: the `plan` and `apply` jobs in `terraform-apply.yml`, and the `destroy` job in `terraform-destroy.yml`. Change only the `name:` line:

   ```yaml
   jobs:
     plan:                       # the job ID: leave it alone
       name: "Plan | run01 | 2026-12-26 14:05 EST"
   ```

   ```yaml
     apply:                      # the job ID: leave it alone
       name: "Apply | run01 | 2026-12-26 14:05 EST"
   ```

   ```yaml
   jobs:
     destroy:                    # the job ID: leave it alone
       name: "Destroy | run01 | 2026-12-26 14:05 EST"
   ```

✅ Keep the **double quotes**.  
❌ `name: Plan run #1` without quotes. In YAML, a space followed by `#` starts a **comment**, so GitHub sees only `Plan run`.

> 💡 GitHub has its own run number, but it starts again at **1** in every new repo. That's why you write your own.

### 9.5 Evidence for each run

Every screenshot must show your **computer's clock with the date**.

| Screenshot | It must show |
|------------|--------------|
| `runNN_commits.jpg` | **Your** repo's commit history (`…/wk11-runNN-ABC/commits/main`), with your `runNN: …` commit at the top. Aaron's older commits are below it. That's normal, because you cloned his repo |
| `runNN_pipeline.jpg` | The workflow run's summary page in **your** repo: both jobs **green**, with your stamped names readable |
| `runNN_vpc.jpg` | The AWS console in **`us-east-1`**, with `tf-actions-vpc` and its **VPC ID** |
| `runNN_destroy.jpg` | The destroy job's log, with the stamped job name and **`Destroy complete! Resources: 1 destroyed.`** Blur your account number if it appears |
| `runNN_spotter.jpg`<br>(**at least one run**) | Taken by **your spotter**, after your push: your repo's commit history on GitHub, with your `runNN: …` commit at the top, the clock, and **your spotter's initials** written on the image |

Put this table in your `lesson4b_github_actions/README.md`:

| Run | Date (local) | Repo URL | State key | Stamp | Spotter check (at least one run) | VPC ID | Destroyed? |
|-----|--------------|----------|-----------|-------|------------------------------|--------|------------|
| 01 | 2026-12-26 | https://github.com/YourGitHubName/wk11-run01-ABC | wk11/run01/terraform.tfstate | 2026-12-26 14:05 EST | Spotter's initials, 14:12 EST | vpc-0abc123example | Yes — 1 destroyed |
| … | | | | | | | |
| 07 | | | | | | | |

(The first row is an example. Replace it. The table has **7 rows**.)

| Rule | Result |
|------|--------|
| Two runs share a repo | **Automatic failure for the week** |
| No run has a spotter screenshot with your spotter's initials | **None of the seven runs get credit** until one does. **Half credit** if you submit `spotter_outreach.jpg` (Section 11) |
| You took the spotter screenshot yourself | It doesn't count as a spotter check |
| The repo name doesn't follow `wk11-run##-<initials>` | That run doesn't count |
| A commit history includes another run's commits | That run doesn't count |
| The job names have no run number or no timestamp | That run doesn't count |
| Two runs have the same VPC ID | Neither run counts |
| The same screenshot is used for two runs | Neither run counts |
| No destroy screenshot | That run doesn't count. Destroy the VPC **now** |
| An access key appears anywhere | That run doesn't count. **Delete the key in IAM now** |

---

## 10. Required — CI/CD interview quiz (limited by your group)

**Submission:** `cicd_interview_YourNameHere.txt`

Twelve questions an interviewer could ask after reading "GitHub Actions" on your résumé: **3 easy, 6 medium, 3 hard**.

**Do it as a mock interview.** Get on a call with your **group**. Any size works. Take turns: one person reads the question like an interviewer, one answers without notes, and someone asks a follow-up. Then **write your own answer, in your own words**, in **3–6 sentences**.

- **Meet at least twice**, on **different days**. Twelve questions in one sitting turns into reading aloud.
- Not everyone has to make every session, but **somebody from your group** has to be there for each question.
- Your spotter can be in your group, but don't let them be the only person you ever talk to.
- **A question you did alone doesn't count this week**, unless you can show that nobody replied to you (Section 11). If your group covered 8 questions, you get credit for 8.

```text
CI/CD INTERVIEW QUIZ — YourNameHere
My group: <full names>

Q1:
Asked by:
Also there (if anyone):
Follow-up question I got:
Answer:
Sources:

Q4:
Asked by:
Also there (if anyone):
Follow-up question I got:
Answer:
Sources:
Doc link:
...
```

| Rule | Result |
|------|--------|
| **Asked by** doesn't name someone from your group | That answer doesn't count. **Half credit** if you submit `spotter_outreach.jpg` (Section 11) |
| The follow-up question is missing | That answer doesn't count |
| An answer has no **Sources** line | That answer doesn't count |
| Two students' answers match word for word | Neither answer counts |
| An AI chat helped, but isn't listed in **Sources** | That answer doesn't count |
| A medium or hard answer has no **Doc link** (GitHub, Terraform, or AWS docs) | That answer doesn't count |

> 🔒 Sharing an AI chat link? Open it first and check that it has no keys, tokens, account numbers, or `.env` contents.

### 10.1 Easy (1–3)

1. What are **continuous integration**, **continuous delivery**, and **GitOps**? Where do you see each one in this week's pipeline?
2. Explain **workflow, event, job, step, and runner**, using your own `terraform-apply.yml` as the example.
3. How is **GitHub Actions** different from **Jenkins**? Give one reason a company might pick each.

### 10.2 Medium (4–9)

4. The `plan` and `apply` jobs run on **different machines**. How does the plan get from one to the other? Why not run `terraform apply -auto-approve` instead?

   > 💡 **Hint:** look for upload and download in the workflow. Then ask what could change between the two jobs.

5. How does the pipeline log in to AWS? Where is the key stored, who can see it, and what would you do if it leaked?

   > 💡 **Hint:** the first thing to do has nothing to do with Git.

6. What would happen if you deleted the `backend "s3"` block and pushed twice?

   > 💡 **Hint:** where would the state file be after push 1? What would push 2 think already exists?

7. Two teammates push to `main` one minute apart. What could go wrong, and what two things can protect you?

   > 💡 **Hint:** one is in `main.tf`. The other is a workflow setting that starts with **c**.

8. A pipeline is red. Walk me through how you find the cause. Use one of your own red runs as the example. If every run was green, use a groupmate's.

   > 💡 **Hint:** first red step or last red step?

9. You need to add a step to a production workflow that you didn't write. How do you work out what the file does, and how do you test your change without breaking the deploy?

   > 💡 **Hint:** Section 8. When does it run, and which step changes something real?

### 10.3 Hard (10–12)

10. **Security:** replace the stored AWS keys with **OIDC**. How does AWS decide whether to trust a job? What happens if the trust policy is too loose?

    > 💡 **Hint:** look up the `sub` claim, and what a `*` in it would allow.

11. **Supply chain:** your workflow uses `actions/checkout@v7`. Who controls what that tag points to? How would you make sure the code you run tomorrow is the code you reviewed today, and what does that cost you?

    > 💡 **Hint:** GitHub's secure use page talks about pinning to a full-length commit SHA.

12. **Design:** a company has **dev, staging, and prod**, and prod needs a human's approval. Design the pipeline. Where does each environment's state live, who can approve, and what happens if nobody answers?

    > 💡 **Hint:** think about Week 9's question 10, then look up GitHub **environments**. "Nobody answered" needs a safe default.

---

## 11. Required — Spotter and group log

**Submission:** `spotter_YourNameHere.txt`

 

> ⚠️⚠️⚠️ **WARNING: THIS HOMEWORK IS NOT A SOLO JOB** ⚠️⚠️⚠️
>
> 🚨 **Not working with your spotter or group** to get the homework done is an **AUTOMATIC FAILURE FOR THIS WEEK.** 🚨
>
> 🚨 **Submitting your repo without this file** is an **AUTOMATIC FAILURE FOR THIS WEEK**, even if everything else is perfect. 🚨
>
> 📅 Set your times **today**, before people travel.

 

This log is the proof for Sections 9 and 10. Fill it in **as you go**, not on Tuesday morning.

```text
SPOTTER AND GROUP LOG — YourNameHere

PART 1: MY SPOTTER
Spotter: <full name>

Runs they checked for me (at least one):
Run | Date and time | Commit ID | What they caught, or "all good"
01  |               |           |

Runs I checked for them (I took the screenshot and wrote my initials on it):
Run | Date and time | Commit ID | What I caught, or "all good"

PART 2: MY GROUP
Group: <full names>

Session | Date and time | Who was there | Quiz questions we covered
1       |               |               |
2       |               |               |

PART 3: WHAT HAPPENED
What I learned from them (3+ sentences, something specific):
What I helped them with (3+ sentences, something specific):
Where we got stuck, and how we got out:
```

✅ "Run 03: she saw that my key still said `run02`. I was sharing run 2's state file and didn't know."  
❌ "We worked together and it went great."

Your log gets compared with theirs. The names, times, and runs should match. The **wording** shouldn't.

**If someone disappears:** any classmate can stand in as your spotter for a run, and you can join another group. Write down who it was. **Tell the Class 8 admins first, then Theo**, and do it **before** the deadline, not after.

**If you reached out and nobody replied**, you won't fail automatically, and you can still get **half credit** for your runs and your quiz. Show that you tried:

1. Screenshot your messages, with the **dates** showing. They must be from **before the deadline**. Save them as `screenshots/spotter_outreach.jpg`.
2. Still turn in `spotter_YourNameHere.txt`. In Part 3, write who you contacted, when, and how.

In your quiz, write `Solo, no reply` for **Asked by** and the follow-up question on any question you did alone.

**No `spotter_outreach.jpg`, no half credit.** For **full** credit, your runs still need a spotter check, and your quiz answers still need someone from your group. So find a stand-in as early as you can.

| Rule | Result |
|------|--------|
| `spotter_YourNameHere.txt` is missing from your repo, or it names nobody | **Automatic failure for the week** |
| The person you named says it didn't happen | **Aaron or Rob talks to both of you first.** Nobody fails on one person's word |
| You reached out, got no reply, and can show it | **No automatic failure**, and **half credit** for the runs and quiz answers you did alone. You must submit `spotter_outreach.jpg` |
| Your spotter's log doesn't show the run you say they checked | It doesn't count as a spotter check |
| Two logs match word for word | Neither log counts. Rewrite yours |

---

## 12. Evidence table (put this in your `lesson4b_github_actions/README.md`)

| Item | File | Done? |
|------|------|-------|
| Maarek SAA — Section 8 (ELB & ASG) quiz completed | `screenshots/Maarek_Section8_quiz.jpg` | Yes / No |
| Maarek SAA — Section 11 (Classic Solutions Architecture) quiz completed | `screenshots/Maarek_Section11_quiz.jpg` | Yes / No |
| Terraform cert course — Sections 5–6 watched, code written and run | `udemy/tf_cert/`, `screenshots/Udemy_TFCert_Sections5-6.jpg`, `screenshots/Udemy_TFCert_run.jpg` | Yes / No |
| AWS Terraform course — Section 4 watched, code written and run | `udemy/aws_tf/`, `screenshots/Udemy_AWSTF_Section4.jpg`, `screenshots/Udemy_AWSTF_run.jpg` | Yes / No |
| Week 7 complete, including BAM_7.1–7.7 | `../lesson4_vpc/` | Yes / No |
| Weeks 8 and 9 complete, including the 21 runs and BAM_8.1 | `../lesson4a_terraform/` | Yes / No |
| S3 static website: site, error page, one-object update, destroy | `s3-static-site/`, `screenshots/s3_site_apply.jpg`, `s3_site_live.jpg`, `s3_site_error.jpg`, `s3_site_destroy.jpg` | Yes / No |
| S3 website questions, all four answered | `lesson4b_notes.md` | Yes / No |
| 7 full pipeline runs, 7 repos | `runs/run01/` … `runs/run07/` | Yes / No |
| At least one spotter check, with their initials | `runs/runNN/runNN_spotter.jpg` | Yes / No |
| Run table (Section 9.5) | in this README | Yes / No |
| CI/CD interview quiz, with my group | `cicd_interview_YourNameHere.txt` | Yes / No |
| Spotter and group log | `spotter_YourNameHere.txt` | Yes / No |
| Only if nobody replied: proof that I reached out | `screenshots/spotter_outreach.jpg` | Yes / No / Not needed |

Under the table, add:

- **Which run(s) my spotter checked:**
- **Quiz questions I covered with my group:** ___ of 12
- **Links to my Week 7 and Weeks 8–9 folders:**
- **Items from Weeks 7–9 that I finished this week:**
- **Items still missing, and when I'll finish them:**
- **Confirmation that my S3 website is destroyed:**
- **Confirmation that no `tf-actions-vpc` is left in `us-east-1`:**
- **Confirmation that the `github-actions-wk11` access key is deleted** (delete it after your last run and BAM):

---

## 13. Deep dive (no submission)

Nothing to turn in for this section. **BAM work assumes you've watched or read at least half of the deep-dive content.**

### Topic 1 — GitHub Actions in depth

| Read | Watch |
|------|-------|
| [Workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows) | Zachary Huang — [Give Me 27 Minutes, I'll Make CI/CD Click Forever](https://www.youtube.com/watch?v=ySw7u7Zn_P4) (~27 min). Tests, deploys, pull requests, and rollbacks in one pipeline. Start here |
| [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) | KodeKloud — [GitHub Actions Tutorial: Advanced Concepts (Part 1)](https://youtu.be/E2RRxcq_08E) ⚠️ **~1.5 hours** |
| [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) and [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) | KodeKloud — [GitHub Actions Tutorial: Advanced Concepts (Part 2)](https://youtu.be/TKj0KyX8m8o) ⚠️ **~1 hour** |
| [Control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) | Abhishek Veeramalla — [Day-20: GitHub Actions, Actions vs Jenkins](https://youtu.be/K3RqgDPCjYs) (~22 min) |
| [Store and share data with artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data) | freeCodeCamp — [GitHub Actions Certification: Full Course](https://youtu.be/Tz7FsunBbfQ) ⚠️ **~3 hours** |

**Lab hook:** `actions/upload-artifact` skips **hidden files** unless you tell it not to. Look at the `path:` list in `terraform-apply.yml`. Which of the two files is hidden? Download the artifact from one of your runs and check what's really in it. Then find the setting in the [action's README](https://github.com/actions/upload-artifact) that changes this.

### Topic 2 — Pipeline security

| Read | What it covers |
|------|----------------|
| [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) (GitHub) | Script injection, pinning actions to a commit SHA, and least privilege |
| [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) (GitHub) | How a job proves who it is without a stored key |
| [Set up OIDC in GitHub Actions for AWS](https://www.freecodecamp.org/news/how-to-set-up-openid-connect-oidc-in-github-actions-for-aws/) (freeCodeCamp) | A full walkthrough. Check its `sub` format against BAM_11.7 |

**Research points:**

- The lesson's workflow sets `permissions: contents: read`. What could a stolen workflow token do without that line?
- Read how GitHub [compares strings](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) in an expression. Does `DESTROY` have to be in capitals for the check to pass?

### Topic 3 — Importing, locking, and recovering state

| Read | What it covers |
|------|----------------|
| [State locking](https://developer.hashicorp.com/terraform/language/state/locking) and [`terraform force-unlock`](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) | What a lock protects, and why force-unlock is a last resort |
| [`import` block](https://developer.hashicorp.com/terraform/language/block/import) | Bringing a resource that already exists back under Terraform |
| [`terraform state rm`](https://developer.hashicorp.com/terraform/cli/commands/state/rm) | Making Terraform forget something without deleting it |

**Lab hook:** if someone cancels a workflow in the middle of an apply, what might be left behind in your S3 bucket?

### Topic 4 — The AWS Well-Architected Framework: pipelines

The **Well-Architected Framework** is AWS's official set of best practices ([overview](https://aws.amazon.com/architecture/well-architected/), [the six pillars](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)). AWS reorganized it in **November 2026**, so older courses and blog posts use different numbers for some of these practices.

| Read | Pillar | What it says | Where you did it this week |
|------|--------|--------------|----------------------------|
| [OPS03-BP04 — Fully automate integration and deployment](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops03-bp04.html) | Operational excellence | Automate the path from check-in to deployment | Section 9 — every push |
| [OPS03-BP01 — Adopt a configuration, build, and release pipeline](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops03-bp01.html) | Operational excellence | Track every change, so you can go back | Your commit history screenshots |
| [REL08-BP05 — Deploy changes with automation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel08-bp05.html) | Reliability | Remove manual steps, where mistakes creep in | `plan`, artifact, `apply` |
| [SEC02-BP02 — Use temporary credentials](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec02-bp02.html) | Security | Prefer credentials that expire | **Not yet.** BAM_11.7 fixes it |
| [SEC03-BP03 — Analyze public and cross-account access](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec03-bp03.html) | Security | Allow public access only where it's needed | Section 7 — your website bucket |

**Think about:** which of these five would your work fail in an audit today?

---

## 14. "Be A Man" (BAM) extra credit

Every step of [Lesson 4B](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4b_github_actions/README.md), and everything you can build on top of it, is now fair game. Everything here is optional, and it **assumes you've watched or read at least half of the deep dive** (Section 13).

> 🏋️ **Want reps without a big setup? Start with BAM_11.9, 11.10, and 11.11.** They're free, they're quick, and they make the quiz easier.

**Rules for every BAM:**

- **Finish Section 9 before BAM_11.1–11.8.** They assume you can set up a pipeline without looking. BAM_11.9 and 11.10 make good warm-ups **before** your runs.
- Each BAM that uses GitHub gets **its own new public repo**, named `wk11-bamN-YourNameHere`, with its own state key, such as `wk11/bam1/terraform.tfstate`.
- Unless a BAM says otherwise, start from a **fresh clone of Aaron's repo**, with your S3 backend settings, as in Section 9.3.
- When a BAM tells you to change the **`Push` tag**, first add `"Push" = "1"` to the VPC's `tags` block. Then change the number to make a harmless change you can see.
- **Every screenshot proves its time:** terminal screenshots show `whoami && date`, and every screenshot shows your **computer's clock with the date**.
- Put every BAM screenshot in `bam11/screenshots/`, and the code you wrote in `bam11/`. Never state, plans, `.tfvars`, or `.env`.
- Add a **BAM** section to `lesson4b_notes.md` with your answers.
- **Every BAM that builds something ends with a destroy.** All BAMs are due **Tuesday, January 5, 2027, at 12:00 PM Eastern Time**.

> 🔒 **Never show** AWS keys, Slack or Jira tokens, or `.env` contents in any screenshot, commit, or AI prompt. **Your repos are public, and so are their logs.** Blur your AWS account number in screenshots.

### BAM_11.1 — Ship the Week 9 network through the pipeline

**Submission:** `BAM_11.1.jpg` and `BAM_11.1_destroy.jpg`

In Week 9 you built the 18-resource class network by hand. Now the pipeline builds it.

> 💸 **COST WARNING:** this network has a **NAT gateway**, which bills by the hour. Deploy and destroy in **one sitting**.

📖 **Docs:** [`aws_nat_gateway`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/nat_gateway) · [`terraform fmt`](https://developer.hashicorp.com/terraform/cli/commands/fmt) · [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)

1. In a new repo, start from Aaron's clone and **delete `main.tf`**. Keep the two workflow files and `.gitignore`.
2. Copy in **one** of these from Week 9:
   - files `0-Auth.tf` to `5-Route.tf` from your `class5/` folder, or
   - your **module** from BAM_9.7 (the root files and `modules/network/`, without `moved.tf`).
3. Add an `A-backend.tf` that points at your bucket, with the key `wk11/bam1/terraform.tfstate`.
4. Push. **Your first push may fail even though this code worked 21 times.** Find out why, fix it, and push again.
5. The plan must say **`18 to add, 0 to change, 0 to destroy`**.
6. Take your screenshots in **`eu-west-1`**, where the class files build. Then run the destroy workflow. It must say **18 destroyed**. Check that the NAT gateway is **Deleted** and the Elastic IP is gone.

`BAM_11.1.jpg` shows the green pipeline and the VPC's **Resource map**, side by side or joined. `BAM_11.1_destroy.jpg` shows `Destroy complete! Resources: 18 destroyed.`

In your notes, answer: which check stopped the first push, and why did nobody notice in Week 9?

---

### BAM_11.2 — Break Terraform itself (no pipeline)

**Submission:** `BAM_11.2a.jpg` to `BAM_11.2f.jpg`

BAM_11.11 breaks the pipeline. These six break **Terraform**, on your own machine, so you can watch closely. It's **free**: one VPC and two subnets.

📖 **Docs:** [State locking](https://developer.hashicorp.com/terraform/language/state/locking) · [`import` block](https://developer.hashicorp.com/terraform/language/block/import) · [`aws_vpc_security_group_ingress_rule`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc_security_group_ingress_rule)

In a new local folder, copy in Aaron's `main.tf`, with your S3 backend and the key `wk11/bam2/terraform.tfstate`. Add a `Push` tag and two subnets, `aws_subnet.a` and `aws_subnet.b`, inside your VPC. Apply, and confirm that `terraform state list` shows **3** resources. Then do the drills in order. **Predict first:** write down what you think will happen before you press Enter.

| Drill | Break it | What you should see | Fix it |
|-------|----------|---------------------|--------|
| **a. Stale plan** | Change the `Push` tag. Run `terraform plan -out=one.plan`, then `terraform plan -out=two.plan`. Apply `one.plan`, then `two.plan` | The second apply is refused: **Saved plan is stale** | Make a new plan |
| **b. Locked state** | Change the tag again. In terminal 1, run `terraform apply` and **stop at the yes prompt**. In terminal 2, run `terraform plan` | Terminal 2: **Error acquiring the state lock**, with who holds it | Answer `no` in terminal 1. **Don't** use `force-unlock` |
| **c. Drift** | In the AWS console, change the VPC's `Name` tag to `Vader`. Run `terraform plan` | Terraform wants to change it back | Apply. The code wins |
| **d. Passes plan, fails apply** | Change subnet `b`'s CIDR to one **outside** your VPC, such as `10.99.1.0/24`. Validate, plan, apply | Validate and plan pass. **AWS** refuses during apply | Read `terraform state list` before you fix it. What's missing now? Put the CIDR back and apply |
| **e. Forgotten resource** | Write down subnet `a`'s ID. Run `terraform state rm aws_subnet.a`, then `terraform plan` | Terraform wants to **create** a subnet that already exists | Add an `import` block with the ID. The plan must say **1 to import, 0 to add** |
| **f. Circular dependency** | Add two security groups, each with an inline `ingress` rule that names the **other** one in `security_groups` | **Error: Cycle** | Take the rules out of both groups. Add two `aws_vpc_security_group_ingress_rule` resources instead |

Each screenshot shows the error (or the plan, for c and e) with your clock. After drill f, run `terraform destroy` and confirm that `terraform state list` is empty.

In your notes, answer:

- In drill b, what could go wrong if you force-unlocked while terminal 1 was in the middle of an apply?
- Drill d passed `validate` **and** `plan`. What does each one actually check? What can only AWS tell you?
- Which of the six would hurt most in production, and why?

---

### BAM_11.3 — Let your spotter pull the trigger

**Submission:** `BAM_11.3.jpg`

On a team, the person who writes a change often isn't the person who runs it. Give your **spotter** access to one pipeline. Your repo is public, so anyone can **look** at it, but only people you invite can **run** a workflow.

📖 **Docs:** [Inviting collaborators](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository) · [Manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)

> 🔒 **Know what you're giving away.** In a personal repo, a collaborator can **push code**. They can't read your secrets on the settings page, but they could change a workflow to use them. Invite only someone you trust, to a repo made for this BAM, and **remove them when you're done**.

1. In a new repo, deploy once yourself, so you know it works.
2. **Settings → Collaborators → Add people**, and invite your spotter.
3. Your **spotter** opens the **Actions** tab, runs the apply workflow with **Run workflow**, then runs the destroy workflow.
4. Remove your spotter's access.

`BAM_11.3.jpg` shows the Actions tab with the runs **manually run by your spotter's username**.

In your notes, answer: how does the log tell you who pressed the button? What would you change so that your spotter could **run** the pipeline but not **edit** it?

---

### BAM_11.4 — An approval gate in GitHub

**Submission:** `BAM_11.4a.jpg`, `BAM_11.4b.jpg`, and `BAM_11.4c.jpg`

Your pipeline applies whatever it's given. A GitHub **environment** can make it stop and wait for a person.

📖 **Docs:** [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)

> ⚠️ **Keep this repo public.** On GitHub's Free, Pro, and Team plans, required reviewers work only in **public** repos. This BAM also hides your account number, so do steps 1–3 **before** your first push.

1. **Hide your bucket name**, because it contains your account number. Delete the `bucket` line from `main.tf`. Save the bucket name as a secret called `TF_STATE_BUCKET`. Then change **all three** init steps to:

   ```yaml
         - name: Terraform Init
           env:
             TF_STATE_BUCKET: ${{ secrets.TF_STATE_BUCKET }}
           run: terraform init -input=false -backend-config="bucket=$TF_STATE_BUCKET"
   ```

2. **Hide your account number.** Under `with:` in **all three** Configure AWS Credentials steps, add:

   ```yaml
             mask-aws-account-id: true
   ```

3. **Create two environments** in **Settings → Environments**: `production` and `production-destroy`. In each one, turn on **Required reviewers**, add your spotter, and turn on **Prevent self-review**. Invite your spotter as a collaborator first.
4. **Attach the jobs.** Add one line under `runs-on` in each job:

   ```yaml
     apply:
       runs-on: ubuntu-24.04
       environment: production
   ```

   ```yaml
     destroy:
       runs-on: ubuntu-24.04
       environment: production-destroy
   ```

5. Push. The plan runs, then the pipeline **waits**. Your spotter reads the plan and **approves** it with a comment.
6. Change the `Push` tag and push again. This time your spotter **rejects** it.
7. Run the destroy workflow. Your spotter approves it.
8. Remove your spotter's access.

| Screenshot | It must show |
|------------|--------------|
| `BAM_11.4a.jpg` | The approved run, with your spotter's name and comment |
| `BAM_11.4b.jpg` | The rejected run, with the apply job **not** run |
| `BAM_11.4c.jpg` | The approved destroy, with `1 destroyed` |

In your notes, answer: why does **Prevent self-review** matter? After the rejection, what does `main` say about the VPC, and what does AWS say? What's the word for that difference?

---

### BAM_11.5 — Every push posts its plan to Jira

**Submission:** `BAM_11.5.jpg`

In BAM_9.4 you posted a plan to Jira by hand. Now a `git push` does it.

📖 **Docs:** [`terraform show`](https://developer.hashicorp.com/terraform/cli/commands/show) · [Variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables) · [Jira: create issue](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-post)

1. In a new repo, make a `scripts/` folder. Save `tfplan_to_jira.py` in it. The full script is in the [Week 9 posting](https://github.com/BalericaAI/SEIR-Foundations/blob/main/module1/lesson4a_terraform/homework/lab4a.0_wk9_homework.md), under BAM_9.4.
2. Add three **secrets**: `JIRA_SITE_URL`, `JIRA_EMAIL`, and `JIRA_API_TOKEN`. Add one **variable**, `JIRA_PROJECT`, with your space key.
3. In the **plan** job, turn off the Terraform wrapper, so `terraform show` gives you clean text:

   ```yaml
         - name: Setup Terraform
           uses: hashicorp/setup-terraform@v4
           with:
             terraform_version: latest
             terraform_wrapper: false
   ```

4. In the same job, add this step **after** Terraform Plan:

   ```yaml
         - name: Post Plan to Jira
           env:
             JIRA_SITE_URL: ${{ secrets.JIRA_SITE_URL }}
             JIRA_EMAIL: ${{ secrets.JIRA_EMAIL }}
             JIRA_API_TOKEN: ${{ secrets.JIRA_API_TOKEN }}
             JIRA_PROJECT: ${{ vars.JIRA_PROJECT }}
           run: |
             PLAN_TXT="network-plan-$(date +%s).txt"
             terraform show -no-color tfplan > "$PLAN_TXT"
             python3 -m venv .venv
             .venv/bin/pip install --quiet requests python-dotenv
             .venv/bin/python scripts/tfplan_to_jira.py \
               --project "$JIRA_PROJECT" \
               --plan-txt "$PLAN_TXT" \
               --why "Week 11: push by $GITHUB_ACTOR, commit ${GITHUB_SHA:0:7}, run $GITHUB_RUN_ID"
   ```

5. Push **twice**, with a real change the second time. You should get **two** tickets.
6. Destroy.

`BAM_11.5.jpg` shows both tickets, with one open: its title, labels, attached plan, and the **commit** in the WHY section. The commit must match your repo's history.

In your notes, answer:

- The ticket is created **before** apply. Does it **stop** apply? What would?
- The Jira step can fail. Should a broken Jira block a deploy? Make the case both ways.

> 💡 If the step says the plan contains a 12-digit number, the script thinks it found your account number. Read the plan before you decide what to do.

---

### BAM_11.6 — The Slack control room

**Submission:** `BAM_11.6a.jpg`, `BAM_11.6b.jpg`, and `BAM_11.6c.jpg`

Give your pipeline its own Slack channel. Every trigger is posted there, and nothing is applied **or destroyed** until an approver replies **yes**.

| Reply in the thread | What happens |
|---------------------|--------------|
| `yes` | The next job runs |
| `no` | The pipeline stops. Nothing changes |
| `investigate` | **On hold.** Nothing runs, and the clock restarts so you can read the plan. You still have to answer `yes` or `no` |
| Nothing for 15 minutes | Counts as **no** |

📖 **Docs:** [`chat.postMessage`](https://docs.slack.dev/reference/methods/chat.postMessage/) · [`conversations.replies`](https://docs.slack.dev/reference/methods/conversations.replies/) · [Concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

**You need three files**, next to this posting in the class repo:

| File | Save it in your repo as |
|------|-------------------------|
| [`BAM_11.6_slack_gate.py`](./BAM_11.6_slack_gate.py) | `scripts/slack_gate.py` |
| [`BAM_11.6_terraform-apply.yml`](./BAM_11.6_terraform-apply.yml) | `.github/workflows/terraform-apply.yml` |
| [`BAM_11.6_terraform-destroy.yml`](./BAM_11.6_terraform-destroy.yml) | `.github/workflows/terraform-destroy.yml` |

Read all three before you use them. The comments explain each part.

**Set up Slack**

1. In your own workspace, create a **public** channel called **`#ga-terraform`**.
2. Lesson 2 used a **webhook**, which can only talk. This gate also has to **listen**, so it needs a **bot token**. Open your Lesson 2 app at [api.slack.com/apps](https://api.slack.com/apps). Under **OAuth & Permissions**, add the bot scopes **`chat:write`** and **`channels:history`**. Then reinstall the app.
3. In the channel, type `/invite @YourAppName`.
4. Copy the **channel ID** (starts with `C`, in the channel's details) and your **member ID** (starts with `U`, in your profile menu).
5. In GitHub, add the secret `SLACK_BOT_TOKEN`, and the variables `SLACK_CHANNEL_ID` and `SLACK_APPROVER_IDS`. To add your spotter as an approver, separate the IDs with a comma. They must be in your workspace.

**Run it four times**

1. **Push.** Reply `investigate`, read the plan in GitHub, then reply `yes`. It applies.
2. **Change the `Push` tag and push.** Reply `no`. Apply is skipped.
3. **Run destroy.** Reply `no`. The VPC is still there.
4. **Run destroy again.** Reply `yes`. It's gone.

| Screenshot | It must show |
|------------|--------------|
| `BAM_11.6a.jpg` | The run 1 thread: the request, `investigate`, the hold message, `yes`, and the approval |
| `BAM_11.6b.jpg` | The channel's history: triggers and results for several runs |
| `BAM_11.6c.jpg` | The run 3 thread (destroy, rejected) next to the GitHub run, with the destroy job **skipped** |

In your notes, answer:

- Why does silence count as **no**?
- The gate job has **no AWS credentials**. Why is that a good idea?
- While you investigate, the runner waits and uses Actions minutes. How would a bigger company avoid paying for a machine that does nothing but wait?

---

### BAM_11.7 — Delete the access key: log in with OIDC

**Submission:** `BAM_11.7.jpg`

The key in your GitHub Secrets never expires. With **OIDC**, GitHub gives each job a signed token, AWS checks it, and the job gets credentials that expire on their own. There's no key to leak.

📖 **Docs:** [OIDC in AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) · [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) · [`aws_iam_openid_connect_provider`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_openid_connect_provider) · [`aws_iam_role`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_role)

> ⚠️ **Most tutorials are out of date on this.** Repos created after **July 15, 2026** use a new subject format that includes ID numbers. Your repo is new, so the older `repo:owner/repo:…` format in most guides **won't match**, and AWS will refuse the login.

1. Create the GitHub repo first. You need its ID. **Don't add any AWS keys to it.**
2. Get your exact subject with the [GitHub CLI](https://cli.github.com/):

   ```bash
   gh api repos/YourGitHubName/wk11-bam7-YourNameHere \
     --jq '"repo:\(.owner.login)@\(.owner.id)/\(.name)@\(.id):ref:refs/heads/main"'
   ```

3. In a **separate local folder**, save [`BAM_11.7_oidc.tf`](./BAM_11.7_oidc.tf). It creates the provider, a role that trusts **only** that subject, and permissions for VPCs and this week's state. Apply it with your own login:

   ```bash
   whoami && date
   terraform init
   terraform plan -out=oidc.plan
   terraform apply oidc.plan
   terraform output
   ```

   Terraform asks for `github_subject` and `state_bucket`. The plan must say **3 to add**.

4. In GitHub, save the `role_arn` output as a secret called `AWS_ROLE_ARN`.
5. In **both** workflow files, change the permissions and **every** credentials step:

   ```yaml
   permissions:
     contents: read
     id-token: write   # lets the job ask GitHub for a signed token
   ```

   ```yaml
         - name: Configure AWS Credentials
           uses: aws-actions/configure-aws-credentials@v6.3.3
           with:
             role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
             aws-region: us-east-1
   ```

6. Push, then destroy with the workflow.
7. **Prove the lock works.** Create a branch called `not-main`, then use **Run workflow** and choose that branch. AWS must **refuse** it.
8. Run `terraform destroy` in the OIDC folder.

`BAM_11.7.jpg` shows a green deploy, the repo's secrets page with **no AWS keys**, and the refused `not-main` run. Join them into one image.

In your notes, answer: which line of the trust policy refused `not-main`? If your job used `environment: production` (BAM_11.4), would this subject still match? Check the OIDC reference.

> If AWS says the provider already exists, your account already has one from another project. Don't delete it. Ask in the class channel how to use an existing provider with a `data` block.

---

### BAM_11.8 — Plan on a pull request, with a security scan

**Submission:** `BAM_11.8a.jpg` and `BAM_11.8b.jpg`

So far, a mistake is found after it reaches `main`. A **pull request** finds it before.

📖 **Docs:** [Events: `pull_request`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Workflow commands: job summaries](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [`aws_default_security_group`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/default_security_group)

1. In a new repo, add a third workflow, `.github/workflows/terraform-pr.yml`:

   ```yaml
   # terraform-pr.yml: checks a pull request. It never applies anything.
   name: Terraform PR Check

   on:
     pull_request:
       branches: [main]

   permissions:
     contents: read

   jobs:
     scan:
       name: Security Scan
       runs-on: ubuntu-24.04
       steps:
         - name: Checkout
           uses: actions/checkout@v7

         # Needs no AWS login: Checkov only reads your .tf files.
         - name: Checkov
           run: pipx run checkov --directory . --framework terraform --quiet --compact

     plan:
       name: Plan for Review
       runs-on: ubuntu-24.04
       steps:
         - name: Checkout
           uses: actions/checkout@v7

         - name: Configure AWS Credentials
           uses: aws-actions/configure-aws-credentials@v6.3.3
           with:
             aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
             aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
             aws-region: us-east-1

         - name: Setup Terraform
           uses: hashicorp/setup-terraform@v4
           with:
             terraform_version: latest
             terraform_wrapper: false

         - name: Format, Init, Validate
           run: |
             terraform fmt -check -recursive
             terraform init -input=false
             terraform validate

         # Puts the plan on the run's summary page, where a reviewer will see it.
         - name: Plan
           run: |
             terraform plan -input=false -no-color -out=tfplan
             {
               echo '## Terraform plan'
               echo '```'
               terraform show -no-color tfplan
               echo '```'
             } >> "$GITHUB_STEP_SUMMARY"
   ```

2. Push everything to `main`, and let it deploy.
3. Create a branch, change the `Push` tag, push the branch, and open a **pull request**.
4. The scan goes **red** with two findings about your VPC. Screenshot it as `BAM_11.8a.jpg`.
5. Deal with **both** findings on the same branch:
   - **Fix one:** add an `aws_default_security_group` resource with no rules, so the default group allows nothing.
   - **Accept one, in writing:** flow logs cost money and this VPC has no traffic. Put a comment **inside** the `aws_vpc` block: `#checkov:skip=CKV2_AWS_11:your reason here`
6. Both checks go **green**. Ask your spotter to read the plan. Then merge.
7. The merge is a push to `main`, so it deploys. Then destroy.

`BAM_11.8b.jpg` shows the pull request with both checks green, and the plan on the run's summary page.

In your notes, answer: when is it right to **skip** a finding instead of fixing it? Who should be allowed to decide? What stops someone from merging while the check is red?

---

### BAM_11.9 — The Food table in YAML

**Submissions:** `food.yml` and `yaml_food.jpg`

Every workflow is a YAML file, and one wrong space can stop the whole pipeline. Start with something simple. The lesson gives you this table, called **Food**:

| Fruit | Vegetables | Meat |
| :--- | :--- | :--- |
| Apple | Carrot | Chicken |
| Banana | Pea | Beef |
| Orange | Spinach | Pork |

Write it **two ways** in one file:

1. **`Food`** — a **map of lists**. Each column is a key, and its value is a list of three items.
2. **`Food_rows`** — a **list of maps**. Each row is one list item with three keys: `Fruit`, `Vegetables`, and `Meat`.

Use spaces, never tabs. Then check it:

```bash
whoami && date
python3 -m pip install pyyaml
python3 -c '
import yaml
d = yaml.safe_load(open("food.yml"))
cols, rows = d["Food"], d["Food_rows"]
assert list(cols) == ["Fruit", "Vegetables", "Meat"], "Food needs 3 keys, in table order"
assert all(len(v) == 3 for v in cols.values()), "each Food list needs 3 items"
assert len(rows) == 3, "Food_rows needs 3 items"
assert rows == [dict(zip(cols, r)) for r in zip(*cols.values())], "the two versions do not match"
print("PASS: both versions hold the same table")
'
```

**`yaml_food.jpg` must show:** `whoami && date`, the contents of `food.yml` (`cat food.yml`), the **PASS** line, and your computer's clock.

**Think about:** which shape looks like `on: push: branches:` in your workflow? Which one looks like `steps:`?

---

### BAM_11.10 — Break and fix the YAML

**Submissions:** `yaml_history.jpg`, `yaml_new_job.jpg`, and the **YAML drills** table in `drills_YourNameHere.md`

YAML fails in two ways. **Loud** failures give you an error. **Silent** failures give you nothing: the file is valid, and it does the wrong thing. You'll cause both, in a repo with **no AWS keys**, so nothing can go wrong.

📖 **Docs:** [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) · [Troubleshooting workflows](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows)

#### Set up

Create a new public repo called `wk11-yaml-YourNameHere`. Add this as `.github/workflows/practice.yml`, push it to `main`, and check that both jobs go green:

```yaml
# practice.yml: a safe workflow for YAML practice. It never touches AWS.
name: YAML Practice

on:
  push:
    branches:
      - main

permissions:
  contents: read

jobs:
  check:
    name: "Check Stage"
    runs-on: ubuntu-24.04

    steps:
      - name: Checkout
        uses: actions/checkout@v7

      - name: List Files
        run: ls -la

  deploy:
    name: "Pretend Deploy Stage"
    runs-on: ubuntu-24.04
    needs: check

    steps:
      - name: Say Hello
        run: echo "Status is ready"

      - name: Show Who Pushed
        run: echo "Pushed by ${{ github.actor }}"
```

#### Six YAML drills

For each drill:

1. **Predict.** Will it be loud or silent? What will GitHub do?
2. **Break it**, and paste the file into the [actionlint playground](https://rhysd.github.io/actionlint/). Did it catch the problem?
3. **Push it** with the message `yaml N: break`, and look at the **Actions** tab.
4. **Fix it** with the message `yaml N: fix`. Get back to green before the next drill.

| Drill | Change this | To this |
|-------|-------------|---------|
| **1. Tab** | The two spaces before `check:` | One **tab** |
| **2. Extra colon** | `run: echo "Status is ready"` | `run: echo Status: ready` |
| **3. Wrong name in `needs`** | `needs: check` | `needs: Check Stage` |
| **4. Typo in an expression** | `${{ github.actor }}` | `${{ githb.actor }}` |
| **5. Hash in a name** | `name: "Check Stage"` | `name: Check Stage #1` |
| **6. Wrong branch** | `- main` | `- mian` |

> 💡 Your editor may turn a tab into spaces, which spoils drill 1. In VS Code, open the Command Palette and run **Indent Using Tabs** first. Switch it back afterwards.

Put this table in `drills_YourNameHere.md`:

| YAML drill | My prediction | Loud or silent? | Did actionlint catch it? | Error, or what I saw instead | Why it happened |
|------------|---------------|-----------------|--------------------------|------------------------------|-----------------|
| 1 | | | | | |

Under the table, answer: which two were hardest to notice, and how would you catch each one on a real team?

#### Add a new section and test it

Now use the steps from Section 8.3 for real, in the same repo:

1. On a branch called `yaml-test`, build a job called `report` in `sandbox.yml`. It prints the **run number**, the **branch**, **who pushed**, and the **time** (`date`).
2. Check it with actionlint, push the branch, and read the log.
3. Move the job into `practice.yml`, so that it runs **after** `deploy`. Give it a stamped name with a timestamp.
4. Delete `sandbox.yml`, merge to `main`, and check that **three** jobs run in order.

| Screenshot | It must show |
|------------|--------------|
| `yaml_history.jpg` | The repo's **Actions** tab, with the red and green runs from the drills and your clock. Join two screenshots if it doesn't fit |
| `yaml_new_job.jpg` | The final green run on `main`, with **three jobs in order**, the `report` job's output, and your clock |

---

### BAM_11.11 — Break and fix the pipeline

**Submissions:** `drill1.jpg` to `drill4.jpg`, `drills_history.jpg`, and the **pipeline drills** table in `drills_YourNameHere.md`

BAM_11.10 broke the **file**. Here the file is fine, and something **around** it is wrong: a secret, the Terraform code, or the backend.

Set up **one more** public repo, `wk11-drills-YourNameHere`, with a fresh clone of Aaron's repo, as in Section 9.3. Use the state key `wk11/drills/terraform.tfstate`. All four drills happen in this **one** repo.

**For every drill, in this order:**

1. **Predict.** Write down which step will fail, and whether anything will be built.
2. **Break it.** Push with the commit message `drillN: break`.
3. **Read.** Find the **first** red step. Copy its exact error line.
4. **Screenshot** the failed step's log, with your clock showing.
5. **Fix it.** Push with the message `drillN: fix`, and get back to green before the next drill.

| Drill | Break it | The step that should fail | After the fix |
|-------|----------|---------------------------|---------------|
| **1. Missing secret** | Add **only** `AWS_ACCESS_KEY_ID` to the new repo, then make your first push | Configure AWS Credentials | Add the second secret, then use **Run workflow**. No commit needed. Green, VPC built |
| **2. Bad format** | Add four extra spaces in front of `cidr_block` in `main.tf` | Terraform Format Check | Run `terraform fmt`. Green |
| **3. Bad reference** | Add the subnet block below. It has a typo | Terraform Validate | Correct the typo. Green, 1 subnet added |
| **4. Wrong bucket** | Add `-nope` to the end of the backend `bucket` | Terraform Init | Remove it. Green |

The subnet for drill 3:

```hcl
resource "aws_subnet" "drill" {
  vpc_id     = aws_vpc.exmaple.id
  cidr_block = "10.0.1.0/24"

  tags = {
    Name = "wk11-drills-subnet"
  }
}
```

When all four are fixed, run **Terraform Destroy** and type `DESTROY`. It must say **2 destroyed**.

**What to turn in**

- **`drill1.jpg` to `drill4.jpg`:** the failed step's log with its error line.
- **`drills_history.jpg`:** the drills repo's **Actions** tab, showing the red and green runs and the final destroy.
- This table in `drills_YourNameHere.md`:

| Pipeline drill | My prediction | Step that failed | Exact error line | Was anything built or changed? | How I fixed it |
|----------------|---------------|------------------|------------------|--------------------------------|----------------|
| 1 | | | | | |

Under the table, answer in 2–3 sentences each:

- Did the `apply` job run in any failed drill? What stopped it?
- Put the four drills in order, from the **earliest** failing step to the **latest**. Why is earlier better?

A **wrong prediction costs nothing**. An empty one does.

---

### Extra credit evidence table

| Item | Requirement | Due | Screenshot(s) | Done? |
|------|-------------|-----|---------------|-------|
| BAM_11.1 | Week 9 network through the pipeline: 18 added, 18 destroyed | Jan 5 | `BAM_11.1.jpg`, `BAM_11.1_destroy.jpg` | Yes / No |
| BAM_11.2 | Six Terraform failures, caused and fixed locally | Jan 5 | `BAM_11.2a.jpg` … `BAM_11.2f.jpg` | Yes / No |
| BAM_11.3 | Spotter triggered both workflows; access removed | Jan 5 | `BAM_11.3.jpg` | Yes / No |
| BAM_11.4 | GitHub approval gate: approved, rejected, destroy approved | Jan 5 | `BAM_11.4a.jpg` … `BAM_11.4c.jpg` | Yes / No |
| BAM_11.5 | Two pushes, two Jira tickets with plans attached | Jan 5 | `BAM_11.5.jpg` | Yes / No |
| BAM_11.6 | Slack channel with history, apply gate, and destroy gate | Jan 5 | `BAM_11.6a.jpg` … `BAM_11.6c.jpg` | Yes / No |
| BAM_11.7 | OIDC login, no stored keys, `not-main` refused | Jan 5 | `BAM_11.7.jpg` | Yes / No |
| BAM_11.8 | Pull request plan and scan: red, then green | Jan 5 | `BAM_11.8a.jpg`, `BAM_11.8b.jpg` | Yes / No |
| BAM_11.9 | Food table in YAML, both versions, PASS | Jan 5 | `yaml_food.jpg`, `food.yml` | Yes / No |
| BAM_11.10 | Six YAML drills, plus a new job, tested on a branch first | Jan 5 | `yaml_history.jpg`, `yaml_new_job.jpg` | Yes / No |
| BAM_11.11 | Four pipeline failures, caused and fixed | Jan 5 | `drill1.jpg` … `drill4.jpg`, `drills_history.jpg` | Yes / No |

**Screenshot guidance:** Do not expose AWS access keys, secret keys, session tokens, Slack bot tokens, Jira API tokens, `.env` contents, your AWS account number, or other secrets in any screenshot.

---

## 15. Definition of done

 

> ⚠️⚠️⚠️ **WARNING: THREE WAYS TO FAIL THIS WEEK AUTOMATICALLY** ⚠️⚠️⚠️
>
> 🚨 **1. Using a single repo for more than one run.** 🚨
>
> 🚨 **2. Not working with your spotter or group to get the homework done.** 🚨 (Reached out and got no reply? See Section 11.)
>
> 🚨 **3. Submitting your repo without `spotter_YourNameHere.txt`.** 🚨
>
> 📅 Everything is due **Tuesday, January 5, 2027, at 12:00 PM Eastern Time**. Past the deadline? Submit **anyway**. Late work still counts.

 

**Required**
- [ ] I completed the Maarek SAA **Section 8** and **Section 11** quizzes and uploaded both screenshots, each with my score and my clock.
- [ ] I finished the **Terraform cert course, Sections 5–6**, and the **AWS Terraform course, Section 4**. I **wrote and ran all the code myself**, it's in `udemy/`, and all four screenshots are uploaded.
- [ ] I watched every required video in Section 4.2, read the docs in Section 4.3, and read Sections 5 and 8. (No evidence needed.)
- [ ] Weeks 7, 8, and 9 are complete, and my README links them and lists what I finished this week.
- [ ] **One apply built my S3 website**, its error page works, my header change planned as **1 to change**, and one destroy removed it all. All four screenshots are uploaded, my code is in `s3-static-site/`, and my four answers are in `lesson4b_notes.md`.
- [ ] I did **7 full runs in 7 new repos**. Each run has all **eight steps**: new repo, fresh clone, S3 backend, new remote, push, green pipeline, confirmed in AWS, destroyed.
- [ ] Every run repo is named **`wk11-run##-<initials>`**.
- [ ] 🤝 **My spotter checked at least one run**. I have their screenshot with their initials on it, and I did the same for them.
- [ ] Every run has its **own state key** and **stamped job names** with the run number and a timestamp.
- [ ] Each `runs/runNN/` folder has `runNN_commits.jpg`, `runNN_pipeline.jpg`, `runNN_vpc.jpg`, and `runNN_destroy.jpg`.
- [ ] My README has the **7-row** run table and the evidence table, with every line under them filled in.
- [ ] 🤝 `cicd_interview_YourNameHere.txt` answers all **12** questions in my own words. **Someone from my group** worked through each one with me, over **two or more sessions**.
- [ ] `spotter_YourNameHere.txt` is **in my repo** (no file is an automatic failure). It has all three parts, and it matches my spotter's and my group's logs.
- [ ] Every VPC from this week, my S3 website, and everything I built for Udemy, is **destroyed**, and I **kept** my S3 state bucket and all seven repos.
- [ ] I deleted the `github-actions-wk11` access key after my last pipeline.
- [ ] No key, token, or state file is in any screenshot or commit, and my account number is blurred in screenshots.
- [ ] I committed and pushed everything to my GitHub repository by **Tuesday, January 5, 2027, 12:00 PM Eastern Time**.

**Extra credit** (due **Tuesday, January 5, 2027, at 12:00 PM Eastern Time**)
- [ ] **BAM_11.1:** the pipeline built and destroyed the 18-resource Week 9 network, and no NAT gateway or Elastic IP is left.
- [ ] **BAM_11.2:** I broke Terraform six ways and fixed each one.
- [ ] **BAM_11.3:** my spotter ran both workflows, and I removed their access.
- [ ] **BAM_11.4:** a GitHub environment held my pipeline for approval, and my account number is hidden.
- [ ] **BAM_11.5:** each push posted its own plan to Jira.
- [ ] **BAM_11.6:** nothing applied or was destroyed without a **yes** in Slack.
- [ ] **BAM_11.7:** the pipeline logged in to AWS with no stored key.
- [ ] **BAM_11.8:** a pull request showed its plan and passed a security scan before it merged.
- [ ] **BAM_11.9:** `food.yml` holds the Food table two ways, and `yaml_food.jpg` shows **PASS**.
- [ ] **BAM_11.10:** six YAML drills, and a new `report` job that I tested on a branch first.
- [ ] **BAM_11.11:** four pipeline drills, with a prediction and an error line for each.
- [ ] Every BAM is destroyed, my code is in `bam11/`, and no secret appears anywhere.

> **Chewbacca's final assessment:** RRRRAAAWWWRRR! You cloned one repo and turned it into seven pipelines of your own. You can open a stranger's YAML and say what it does, what you'd change, and what you'd never touch. And you had a second pair of eyes on your work. Keep those people close. Armageddon is coming: your name goes on your own submission, but nobody survives it alone. Your laptop doesn't build infrastructure anymore. Your commits do. Next time, we ask the pipeline a harder question: who said you could?
