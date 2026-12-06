# AWS Cloud Practitioner (CCP) — Business Partner Overview

**Project:** Balerica AWS Cloud Practitioner Video Course  
**Version:** 1.0 — December 6, 2026  
**Format:** Self-paced, prerecorded online video course  
**Jira project:** [Balerica_CCP (CCP)](https://theowaf.atlassian.net/jira/software/projects/CCP)  
**Master Epic:** [CCP-1 — AWS CCP Video Course](https://theowaf.atlassian.net/browse/CCP-1)

## 1. Executive summary

We are developing an introductory Amazon Web Services (AWS) Cloud Practitioner course designed for students with little or no prior cloud or IT experience. It will be a **self-paced video product**, similar in delivery to a Udemy course, rather than a live classroom program.

The objective is to help beginners understand what cloud computing is, why businesses use AWS, and how to recognize and perform limited, guided tasks in the AWS Management Console. The course supports preparation for the **AWS Certified Cloud Practitioner (CCP)** certification, but practical understanding takes priority over memorizing exam answers.

The curriculum is organized into **30 sections and 150 planned core video lessons**, with knowledge checks throughout. It is intentionally distinct from our more demanding **SEIR Foundations** program, which approaches AWS Solutions Architect Associate-level material and extends into Terraform, DevOps, AI, and application engineering.

**Core promise:** Make cloud computing understandable and accessible to absolute beginners, while providing a credible stepping stone to more advanced technical education.

## 2. Business rationale and positioning

Some prospective students need a gentler entry point than SEIR Foundations. They want a structured introduction to cloud technology, familiar business examples, and demonstrations they can follow without programming or command-line skills.

This course is intended to:

- Serve beginners who are not yet ready for an engineering-oriented curriculum.
- Give students an asynchronous learning option without scheduled classes.
- Build confidence with AWS terminology, services, basic security, and cloud costs.
- Support Cloud Practitioner exam preparation through understanding and practice.
- Establish a natural pathway into more advanced cloud and AI courses.

**Product positioning:** A practical, beginner-first AWS CCP course, with granular explanations and guided Console demonstrations. It is **not** marketed as a substitute for hands-on professional experience or as a guarantee of employment, certification, or job readiness for independent production administration.

## 3. Target students

**Primary audience**

- People entering IT or cloud computing for the first time.
- Career changers who need an accessible introduction to AWS.
- Students who feel intimidated by terminals, scripting, infrastructure-as-code, or complex diagrams.
- Business and support personnel who need to understand foundational cloud concepts.
- Learners preparing for the AWS Cloud Practitioner certification.

**Assumed prerequisites:** Basic computer literacy, a web browser, and willingness to learn. No prior programming, networking certification, AWS account experience, or professional IT background is assumed.

## 4. Delivery model and teaching principles

The learning experience is **fully prerecorded and self-paced**:

- Students watch short, topic-specific video lessons in sequence.
- Instructors explain terminology from first principles without assuming prior knowledge.
- Simple diagrams and real-world business scenarios establish context before technical demonstrations.
- Where appropriate, students follow numbered, **ClickOps-first** AWS Console walkthroughs.
- Each lesson ends with a short quiz and answer explanations; sections have cumulative tests.
- Students can revisit recordings, explanations, and supporting materials as needed.

**Scope boundaries:** No mandatory command line, programming, Terraform, Git, CI/CD, DevOps, or container deployment. Some advanced AWS services may be introduced at a conceptual level because they are relevant to cloud awareness or certification coverage, but students are not expected to engineer them.

No live teaching, cohort meeting, or group project is required to complete the course.

## 5. Curriculum: 30 sections

| Phase | Sections | Focus |
|---|---|---|
| **1. Foundations** | 1–5 | Cloud basics, Internet fundamentals, AWS orientation, account safety, workplace context |
| **2. Identity and Security** | 6–10 | IAM, policies, multi-account awareness, shared responsibility, data protection, security services |
| **3. Compute and Applications** | 11–15 | EC2, storage, scaling concepts, introductory serverless/containers, websites |
| **4. Networking, Storage and Data** | 16–20 | VPC basics, networking, S3, storage options, databases and analytics |
| **5. Operations and Business Services** | 21–25 | Monitoring, deployment concepts, integration services, introductory AI, billing and support |
| **6. Business Application and Exam Preparation** | 26–30 | Architecture literacy, migration, basic troubleshooting, beginner capstone, exam review |

### Full section list

1. Welcome to Cloud Computing
2. Understanding the Internet
3. Introduction to AWS
4. AWS Accounts, Billing, and Safety
5. Your First Day as a Cloud Employee
6. AWS Identity and Access Management
7. Working with IAM Policies
8. AWS Organizations and Account Management
9. AWS Shared Responsibility and Data Protection
10. Security Services and Threats
11. Introduction to Amazon EC2
12. EC2 Storage and Backups
13. Load Balancing and Auto Scaling
14. Containers and Serverless Computing *(conceptual introduction)*
15. Deploying Websites and Applications
16. Amazon Virtual Private Cloud
17. AWS Networking Services
18. Amazon S3 Object Storage
19. Other AWS Storage Services
20. Databases and Analytics
21. Monitoring and Observability
22. Infrastructure and Deployment Management *(conceptual, no scripting)*
23. Messaging and Application Integration
24. AI, Machine Learning, and AWS *(introductory awareness)*
25. AWS Billing, Pricing, and Support
26. AWS Architecture Fundamentals
27. Business Continuity and Cloud Migration
28. Practical AWS Troubleshooting
29. AWS Business Simulation Project
30. Cloud Practitioner Examination Preparation

Each section is designed around **five core lessons**, for a total of **150 planned lessons**. The lesson names and instructional activities are documented in the corresponding Jira Stories.

## 6. Video production standard (v1.1)

Each lesson follows a repeatable structure:

1. **Learning objective:** State one clear concept students will learn.
2. **Plain-language explanation:** Define terms using familiar analogies.
3. **Business example:** Explain why an organization uses the service or concept.
4. **Visual teaching:** Show simple diagrams, examples, or annotated screens.
5. **Console demonstration:** Guide students through ClickOps or a read-only tour when appropriate.
6. **Reinforcement:** Recap key facts and address a common misconception.
7. **Knowledge check:** Present a five-question quiz with explanatory feedback.

The working lesson-length target is **10–15 minutes**, adjusted for complexity. With 150 lessons, this implies roughly **25–37.5 hours of core video**, with approximately 30 hours as an early planning assumption—not a finalized production commitment. Quiz, practice, and review time is additional.

### Standard production assets

- Narration scripts for each lesson.
- Slides and simple visual diagrams.
- Screen-recording plans and applicable ClickOps walkthroughs.
- Downloadable notes, terms, and student-friendly explanations.
- Quiz questions and rationales.
- Section examinations and answer explanations.
- Captions/transcripts and quality-assurance checks.

Platform capabilities such as adjustable playback speed, progress tracking, transcripts, downloadable resources, and resume functionality are **recommended product requirements**, not confirmed implemented features.

## 7. Assessments and learner outcomes

| Assessment | Planned quantity | Format |
|---|---:|---|
| Lesson quizzes | 150 | Five questions each, with answer explanations |
| Section examinations | 30 | Fifteen questions each |
| Final certification-style practice exam | 1 | 65 questions |

The proposed internal mastery threshold is **80%** for lesson and section assessments, with retries and remediation. The final mock exam helps identify areas requiring review; course thresholds should not be confused with AWS's official certification scoring rules.

By completion, a successful learner should be able to:

- Explain cloud computing, AWS's main service categories, and key terms.
- Distinguish common services such as EC2, S3, RDS, IAM, VPC, and CloudWatch at an introductory level.
- Understand basic shared responsibility, permissions, data protection, and billing concepts.
- Navigate core areas of the AWS Console with guidance.
- Recognize simple business scenarios and select sensible AWS service categories.
- Complete safe beginner exercises and understand why resource cleanup matters.
- Approach the CCP exam with stronger conceptual preparation.

## 8. Beginner capstone: Balerica Bank Lite

Section 29 introduces a **fictional, simplified business scenario** called *Balerica Bank Lite*. Students identify the business requirement, choose appropriate foundational AWS services, follow controlled Console activities where approved, verify basic outcomes, and prepare a short operational handoff.

This is a teaching simulation using fictional data—not a production banking system. It deliberately avoids real financial transactions, advanced application programming, and complex infrastructure deployment.

## 9. Cost, security and student safety

Because new students may not understand AWS charging or security implications, hands-on exercises will use a three-tier approach:

- **Read-only:** Console tours, diagrams, walkthroughs, and simulated incidents.
- **Controlled deployment:** Carefully scoped exercises with account/eligibility checks, explicit cost cautions, and documented cleanup.
- **Instructor demonstration only:** Services or configurations that are expensive, risky, or too complex for a first-time learner.

AWS account plans, pricing, Free Tier eligibility, and Console screens can change. All tutorials must be checked against current AWS documentation and actual account behavior before recording or publishing. A budget alert alone should never be presented as an automatic spending cap.

## 10. Relationship to SEIR Foundations

| Dimension | AWS CCP Video Course | SEIR Foundations |
|---|---|---|
| Audience | Absolute beginners | Learners pursuing deeper cloud engineering skills |
| Format | Self-paced, prerecorded videos | More extensive applied engineering curriculum |
| Target level | Foundational / CCP | Approximately SAA-level foundations plus advanced extensions |
| Hands-on approach | Guided Console / ClickOps | Engineering labs and implementation |
| Coding and automation | Not required | Terraform, DevOps, AI and other advanced topics |
| Intended outcome | Cloud literacy and introductory AWS confidence | Practical cloud design, implementation, and operational capability |

The CCP course is a **front door, not a replacement** for SEIR Foundations.

## 11. Project tracking and current status

The curriculum and production plan have been entered into Jira:

- **Master Epic:** [CCP-1](https://theowaf.atlassian.net/browse/CCP-1) — Overall curriculum and Video Course Production Standard v1.1.
- **Child Stories:** [CCP-2 through CCP-31](https://theowaf.atlassian.net/issues/?jql=project%20%3D%20CCP%20AND%20parent%20%3D%20CCP-1) — 30 Stories, one per course section.
- Each Story includes five planned lessons, the practical learning activity, production deliverables, and acceptance criteria.

**Confirmed as of November 22, 2026:** The parent Epic and all 30 child Stories were created and verified in Jira. **This is a planning milestone, not evidence that recordings, the learning platform, quizzes, or publication are complete.**

## 12. Suggested production roadmap

| Stage | Deliverable | Status |
|---|---|---|
| 1. Curriculum architecture | 30-section outline and video standard | Planned and documented in Jira |
| 2. Reference implementation | Complete Section 1: scripts, videos, slides, quizzes, notes | Not yet confirmed complete |
| 3. Pilot evaluation | Test Section 1 with beginner learners; revise pacing and explanations | Not yet confirmed complete |
| 4. Course production | Record and package the remaining sections | Not yet confirmed complete |
| 5. Platform implementation | Video hosting, learner navigation, assessments, progress tracking | Requirements to confirm |
| 6. Quality and launch | Content accuracy, accessibility, cost safety, certification alignment, publication | Not yet confirmed complete |

## 13. Business decisions still to finalize

These items have **not** been established in the curriculum planning discussion and should be decided before a launch commitment:

- Hosting/LMS platform and video delivery infrastructure.
- Pricing model, enrollment approach, and customer support expectations.
- Who owns recording, editing, instructional design, quiz authoring, and technical QA.
- Production budget and launch schedule.
- Student support model for a fully asynchronous product.
- Pilot size, acceptance metrics, completion benchmarks, and feedback collection.
- Branding, marketing, and any certification-related legal or trademark review.

## 14. Recommended immediate next action

Complete **[CCP-2 — Section 1: Welcome to Cloud Computing](https://theowaf.atlassian.net/browse/CCP-2)** as a polished, end-to-end reference section. Use its actual recording and editing effort to validate lesson duration, production cost, assets, assessments, and student comprehension before forecasting the remaining 29 sections.

---

**Summary for partners:** This initiative is a beginner-first, self-paced AWS Cloud Practitioner video course with 30 sections, 150 planned lessons, practical ClickOps demonstrations, and recurring assessments. Its value is accessibility and granular explanations—not advanced engineering. The curriculum and Jira backlog are established; content production, platform delivery, commercial terms, and launch execution remain to be finalized.
