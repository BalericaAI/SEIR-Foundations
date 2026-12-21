# GitOps Introduction: GitHub Actions with Terraform

## Introduction

**CI/CD (Continuous Integration / Continuous Delivery)** is the practice of automating how code is tested, validated, and deployed whenever changes are made. Instead of engineers manually running commands from their laptops, an automated pipeline handles the work consistently every time.

**GitOps** applies CI/CD principles to infrastructure. Your Git repository becomes the **single source of truth** for your cloud environment:
* Want to create or update infrastructure? Push a change to `main`.
* Want to see who changed what and when? Check the Git commit history.

In this lab, you will use **GitHub Actions** to build two separate workflows for managing AWS infrastructure with Terraform:
1. **Terraform Apply (`terraform-apply.yml`)**: Automatically formats, validates, plans, and applies your infrastructure when you push to `main` (and can also be triggered manually).
2. **Terraform Destroy (`terraform-destroy.yml`)**: A manual-only workflow with a typed confirmation safeguard (`DESTROY`) to tear down your infrastructure safely.

---

## Very Basics of YAML

GitHub Actions workflows are written in **YAML** (*YAML Ain't Markup Language*), a human-readable data format commonly used for configuration files. YAML is a superset of JSON. 

### Key Rules
* **Indentation matters**: YAML uses **spaces** (usually 2 per level) to show hierarchy. **Never use tabs.**
* **Key-value pairs**: Written as `key: value` (note the space after the colon).
* **Lists**: Items start with a hyphen and a space (`- item`).
* **Comments**: Start with `#` and are ignored by the parser.
* **Multiline strings**: Use `|` to preserve line breaks across multiple lines (useful for shell scripts).

### Example

```yaml
# This is a comment
name: Example Config          # Key-value pair

# Nested key-value pairs, aka a map (indentation defines structure)
salary:
  manager: 200000
  engineer: 150000
  HR: 10

# A list
fruits:
  - apple
  - grape
  - kiwi

# A multiline key-value pair
topic: |
  We are learning
  GitHub Actions
```

Next, we can write this table in YAML.

The table is called: **Food**
| Fruit | Vegetables | Meat |
| :--- | :--- | :--- |
| Apple | Carrot | Chicken |
| Banana | Pea | Beef |
| Orange | Spinach | Pork |


---

## Running Terraform in an Automated Environment

When you run Terraform locally, it expects a human at the keyboard. Tt prompts for input, prints colored terminal text, and asks you to type `yes` to confirm. In a CI/CD pipeline, there is no human at the keyboard, so we use specific flags and environment variables to make Terraform non-interactive and predictable.

### Essential Flags
| Flag | What It Does |
|---|---|
| `-input=false` | Prevents Terraform from hanging while waiting for interactive user input. If a required argument is missing, it fails immediately. |
| `-no-color` | Strips ANSI color codes from the output so CI/CD logs stay clean and readable. |
| `-out=tfplan` | Saves the generated execution plan to a binary file (`tfplan`). |
| `-destroy` | Generates a plan that destroys all Terraform-managed resources. |
| `fmt -check -recursive` | Checks that all `.tf` files in the repo are properly formatted and exits with an error if any aren't. |

### Helpful Environment Variables
* **`TF_IN_AUTOMATION=true`**: Tells Terraform it is running in an automated pipeline. It adjusts output messages to remove suggestions for manual follow-up commands.
* **`TF_INPUT=0`**: An environment-variable equivalent to passing `-input=false` to every command.

### Why Output a Plan File (`-out=tfplan`)?
Running `terraform plan` and then `terraform apply -auto-approve` separately is risky: if the cloud environment changes between the two commands, `apply` might make changes you never reviewed.

Saving the plan with `terraform plan -out=tfplan` and passing it to `terraform apply tfplan` guarantees that **Terraform executes the exact changes shown in the plan** It also allows you to separate `plan` and `apply` into different jobs by passing the plan file as an artifact.

For more details, see HashiCorp's guide on [Running Terraform in Automation](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform).

---

## Repository Setup

1. Create a folder for today's lab outside of any existing Git repository.
2. Open VS Code in this folder.
3. Open the VS Code terminal.
4. Run these commands:
   ```bash
   mkdir -p .github/workflows
   touch .github/workflows/terraform-apply.yml .github/workflows/terraform-destroy.yml
   touch .gitignore main.tf
   ```
5. Copy the contents of the `main.tf` file from this repository into the `main.tf` file you just created.
6. Repeat step 5 for `.gitignore` and the `.yml` files in the `.github/workflows` folder, copying each into its matching file.
7. **Create a new empty repository** in your GitHub account, then run the setup commands GitHub provides to link your local folder.
8. **Add your AWS credentials as GitHub Secrets:**
   * Create an IAM user for GitHub Actions, add it to your user group for permissions, and generate an access key.
   * In your GitHub repository, go to **Settings** → **Secrets and variables** → **Actions**.
   * Click **New repository secret** and add:
     * `AWS_ACCESS_KEY_ID`
     * `AWS_SECRET_ACCESS_KEY`
9. Edit `main.tf` with your own values, following the comments in the file.
10. Commit and push the files to your repository to trigger the pipeline.


---

## How Does GitHub Actions Work?

GitHub Actions is an automation platform built directly into GitHub. Whenever an **event** occurs in your repository (like a `push` to `main` or a manual button click), GitHub spins up a fresh virtual machine called a **runner**, checks out your code, and executes the instructions defined in YAML files inside `.github/workflows/`.

### Workflow Manifest Overview

```yaml
name: Example Workflow          # Display name in the GitHub Actions tab

on:                             # Events that trigger this workflow
  push:
    branches: [main]
  workflow_dispatch:            # Enables the manual "Run workflow" button

permissions:                    # Principle of least privilege for the GitHub token
  contents: read

jobs:
  plan:                         # Job ID
    name: Terraform Plan        # Human-readable job name
    runs-on: ubuntu-24.04       # Virtual machine OS for the runner

    steps:
      - name: Checkout          # Uses a pre-built community/official Action
        uses: actions/checkout@v4

      - name: Run a Command     # Runs a shell command directly on the runner
        run: echo "Hello from GitHub Actions"

  apply:
    name: Terraform Apply
    runs-on: ubuntu-24.04
    needs: plan                 # Waits for the "plan" job to succeed first
    steps:
      - name: Apply
        run: echo "Applying..."
```

### Official Documentation
* [GitHub Actions Documentation](https://docs.github.com/en/actions)
* [Workflow Syntax for GitHub Actions](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
* [Using Secrets in GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)
* [Storing and Sharing Data with Artifacts](https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/storing-and-sharing-data-from-a-workflow)

---

## Key Words

* **Workflow**: An automated process defined in a YAML file inside `.github/workflows/`. A repository can have multiple workflows.
* **Event (Trigger)**: A specific activity that starts a workflow, such as `push`, `pull_request`, or `workflow_dispatch` (manual trigger).
* **Job**: A set of steps that execute on the same runner. Jobs run in parallel by default unless linked with `needs`.
* **Runner**: A virtual machine (server/computer) hosted by GitHub (or self-hosted) that executes a job. Each job gets a brand-new, clean runner.
* **Step**: An individual task inside a job, one of the following: a shell command (`run`) or a reusable Action (`uses`).
* **Action**: A reusable, pre-packaged unit of code (like `actions/checkout@v4` or `hashicorp/setup-terraform@v3`) that handles common tasks so you don't have to script them from scratch.
* **Artifact**: Files produced by a job (like our `tfplan` file) that are uploaded so another job can download and use them.
* **Secret**: An encrypted environment variable stored in GitHub (like AWS keys) that workflows can access them without exposing the value in code or logs.