"""
Management command to seed the database with realistic fake jobs.

Covers five branches:
  - Frontend Development
  - Backend Development
  - Software Engineering
  - Cybersecurity
  - Networking

Usage:
    python manage.py seed_jobs
    python manage.py seed_jobs --clear   # wipe seeded jobs first
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Job, UserProfile

# ---------------------------------------------------------------------------
# Employer definitions — one per company
# ---------------------------------------------------------------------------
EMPLOYERS = [
    {
        "username": "employer_nexatech",
        "email": "hire@nexatech.io",
        "password": "NexaTech@2024",
        "full_name": "NexaTech Recruiting",
        "company_name": "NexaTech Solutions",
        "company_website": "https://nexatech.io",
        "company_description": (
            "NexaTech Solutions builds enterprise SaaS products for the logistics "
            "and supply-chain industry. We are a 500-person company headquartered "
            "in San Francisco with remote-first engineering teams."
        ),
        "location": "San Francisco, CA",
    },
    {
        "username": "employer_cloudwave",
        "email": "talent@cloudwave.dev",
        "password": "CloudWave@2024",
        "full_name": "CloudWave HR",
        "company_name": "CloudWave Inc.",
        "company_website": "https://cloudwave.dev",
        "company_description": (
            "CloudWave is a cloud-infrastructure startup offering managed Kubernetes "
            "and serverless platforms. We power hundreds of startups and scale-ups "
            "across North America and Europe."
        ),
        "location": "Austin, TX",
    },
    {
        "username": "employer_shieldcyber",
        "email": "jobs@shieldcyber.com",
        "password": "ShieldCyber@2024",
        "full_name": "ShieldCyber Talent",
        "company_name": "ShieldCyber Labs",
        "company_website": "https://shieldcyber.com",
        "company_description": (
            "ShieldCyber Labs is a pure-play cybersecurity firm providing red-team, "
            "SOC-as-a-service, and compliance automation to Fortune 500 clients. "
            "We are CREST- and ISO-27001-certified."
        ),
        "location": "Washington, D.C.",
    },
    {
        "username": "employer_netpulse",
        "email": "careers@netpulse.net",
        "password": "NetPulse@2024",
        "full_name": "NetPulse HR",
        "company_name": "NetPulse Technologies",
        "company_website": "https://netpulse.net",
        "company_description": (
            "NetPulse Technologies designs and deploys wide-area and data-centre "
            "networks for telecom operators and hyperscalers. Our engineers hold "
            "CCIE, JNCIE, and NSE certifications."
        ),
        "location": "Dallas, TX",
    },
    {
        "username": "employer_devforge",
        "email": "recruit@devforge.io",
        "password": "DevForge@2024",
        "full_name": "DevForge Hiring",
        "company_name": "DevForge Studios",
        "company_website": "https://devforge.io",
        "company_description": (
            "DevForge Studios is a product studio that ships consumer and B2B apps "
            "across web and mobile. We work with Series-A startups to build their "
            "first engineering team and ship v1 fast."
        ),
        "location": "New York, NY",
    },
]

# ---------------------------------------------------------------------------
# Job definitions
# ---------------------------------------------------------------------------
JOBS = [
    # ── FRONTEND DEVELOPMENT ────────────────────────────────────────────────
    {
        "employer_username": "employer_nexatech",
        "title": "Senior React Developer",
        "category": "Frontend Development",
        "job_type": "Full-Time",
        "location": "San Francisco, CA (Hybrid)",
        "salary": "$120,000 – $145,000 / year",
        "description": (
            "We are looking for a Senior React Developer to lead the redesign of our "
            "flagship logistics dashboard used by 10,000+ daily active users.\n\n"
            "**Responsibilities:**\n"
            "- Architect and build reusable component libraries in React 18+ with TypeScript.\n"
            "- Collaborate with UX designers to implement pixel-perfect, accessible interfaces (WCAG 2.1 AA).\n"
            "- Drive performance optimisation: code-splitting, lazy loading, React Query caching.\n"
            "- Mentor 2–3 junior developers through code reviews and pair programming.\n"
            "- Integrate REST and GraphQL APIs; write unit and integration tests with Vitest and Testing Library.\n\n"
            "**Requirements:**\n"
            "- 4+ years of professional React experience.\n"
            "- Strong TypeScript skills; familiarity with Zustand or Redux Toolkit.\n"
            "- Proficiency with Tailwind CSS or CSS-in-JS (styled-components / Emotion).\n"
            "- Experience with Vite or Webpack build tooling.\n"
            "- Familiarity with CI/CD pipelines (GitHub Actions, Vercel).\n\n"
            "**Nice to have:**\n"
            "- Experience with Next.js or Remix.\n"
            "- Contributions to open-source UI libraries."
        ),
        "required_skills": ["React", "TypeScript", "Tailwind CSS", "GraphQL", "Vite", "Testing Library"],
    },
    {
        "employer_username": "employer_devforge",
        "title": "Vue.js Frontend Engineer",
        "category": "Frontend Development",
        "job_type": "Full-Time",
        "location": "New York, NY (On-site)",
        "salary": "$100,000 – $125,000 / year",
        "description": (
            "DevForge Studios is hiring a Vue.js Frontend Engineer to build the web "
            "front-end for a B2B SaaS analytics product from the ground up.\n\n"
            "**Responsibilities:**\n"
            "- Develop single-page application features using Vue 3 Composition API and Pinia.\n"
            "- Build data-visualisation components with D3.js and Chart.js.\n"
            "- Ensure cross-browser compatibility and responsive layouts.\n"
            "- Write end-to-end tests with Cypress.\n"
            "- Participate in sprint planning and daily stand-ups.\n\n"
            "**Requirements:**\n"
            "- 3+ years of Vue.js experience (Vue 3 preferred).\n"
            "- Solid JavaScript / TypeScript foundation.\n"
            "- Experience with RESTful API integration.\n"
            "- Familiarity with Figma for design handoff.\n\n"
            "**Nice to have:**\n"
            "- Experience with Nuxt.js.\n"
            "- Knowledge of WebSockets for real-time dashboards."
        ),
        "required_skills": ["Vue.js", "TypeScript", "Pinia", "D3.js", "Cypress", "REST APIs"],
    },
    {
        "employer_username": "employer_cloudwave",
        "title": "Frontend Performance Engineer",
        "category": "Frontend Development",
        "job_type": "Remote",
        "location": "Remote (US time zones)",
        "salary": "$115,000 – $140,000 / year",
        "description": (
            "CloudWave is looking for a Frontend Performance Engineer focused on Core Web "
            "Vitals, bundle analysis, and runtime optimisation for our developer portal.\n\n"
            "**Responsibilities:**\n"
            "- Profile and improve LCP, FID/INP, and CLS scores across all product pages.\n"
            "- Own the Webpack/Vite configuration; set up module federation for micro-frontends.\n"
            "- Implement server-side rendering (Next.js) where needed.\n"
            "- Establish performance budgets and automate Lighthouse CI checks in pull requests.\n"
            "- Collaborate with backend engineers to design efficient API contracts.\n\n"
            "**Requirements:**\n"
            "- 4+ years of frontend engineering with a performance focus.\n"
            "- Deep knowledge of browser rendering pipeline and V8 profiling.\n"
            "- Experience with Next.js, React, and TypeScript.\n"
            "- Familiarity with CDN configuration (Cloudflare, Fastly).\n\n"
            "**Nice to have:**\n"
            "- Experience with Edge Functions (Vercel/Cloudflare Workers).\n"
            "- Knowledge of HTTP/2 and HTTP/3 caching strategies."
        ),
        "required_skills": ["React", "Next.js", "TypeScript", "Webpack", "Core Web Vitals", "Lighthouse CI"],
    },
    {
        "employer_username": "employer_devforge",
        "title": "UI/UX Frontend Developer (Angular)",
        "category": "Frontend Development",
        "job_type": "Full-Time",
        "location": "New York, NY (Hybrid)",
        "salary": "$95,000 – $115,000 / year",
        "description": (
            "We need an Angular developer who bridges design and engineering to deliver "
            "polished enterprise interfaces for our financial-services clients.\n\n"
            "**Responsibilities:**\n"
            "- Build feature modules in Angular 17+ using standalone components and signals.\n"
            "- Integrate Angular Material and custom design tokens.\n"
            "- Write RxJS-based state management with NgRx.\n"
            "- Conduct accessibility audits and remediation.\n"
            "- Liaise directly with product managers and stakeholders.\n\n"
            "**Requirements:**\n"
            "- 3+ years of Angular experience.\n"
            "- Strong RxJS and reactive-programming knowledge.\n"
            "- Familiarity with Storybook for component documentation.\n\n"
            "**Nice to have:**\n"
            "- Prior experience in fintech or regulated industries.\n"
            "- Knowledge of micro-frontend architecture."
        ),
        "required_skills": ["Angular", "TypeScript", "RxJS", "NgRx", "Angular Material", "Storybook"],
    },
    {
        "employer_username": "employer_nexatech",
        "title": "Frontend Developer Intern",
        "category": "Frontend Development",
        "job_type": "Internship",
        "location": "San Francisco, CA (On-site)",
        "salary": "$30 / hour",
        "description": (
            "A 3-month internship for a frontend enthusiast to work alongside our senior "
            "engineers on real product features.\n\n"
            "**What you will do:**\n"
            "- Implement UI components in React with TypeScript under senior guidance.\n"
            "- Write CSS with Tailwind and ensure responsive layouts.\n"
            "- Fix bugs identified in QA and write unit tests.\n"
            "- Attend design reviews and sprint ceremonies.\n\n"
            "**Requirements:**\n"
            "- Currently enrolled in or recently graduated from a CS or related programme.\n"
            "- Solid HTML, CSS, JavaScript fundamentals.\n"
            "- Basic understanding of React (personal projects accepted).\n\n"
            "**We provide:**\n"
            "- Dedicated mentor, structured learning plan, and project ownership."
        ),
        "required_skills": ["HTML", "CSS", "JavaScript", "React", "Tailwind CSS"],
    },

    # ── BACKEND DEVELOPMENT ─────────────────────────────────────────────────
    {
        "employer_username": "employer_cloudwave",
        "title": "Senior Backend Engineer (Python / Django)",
        "category": "Backend Development",
        "job_type": "Full-Time",
        "location": "Austin, TX (Hybrid)",
        "salary": "$130,000 – $160,000 / year",
        "description": (
            "CloudWave is hiring a Senior Backend Engineer to own the core API services "
            "that power our managed-Kubernetes control plane.\n\n"
            "**Responsibilities:**\n"
            "- Design and build RESTful and gRPC services in Python (Django REST Framework, FastAPI).\n"
            "- Optimise PostgreSQL queries; design efficient schemas and indexes.\n"
            "- Build background task pipelines with Celery and Redis.\n"
            "- Implement comprehensive test coverage (pytest) targeting 90%+.\n"
            "- Conduct API design reviews and maintain OpenAPI documentation.\n\n"
            "**Requirements:**\n"
            "- 5+ years of Python backend development.\n"
            "- Strong PostgreSQL and Redis knowledge.\n"
            "- Experience with Docker and Kubernetes for local development.\n"
            "- Familiarity with event-driven architecture (Kafka or RabbitMQ).\n\n"
            "**Nice to have:**\n"
            "- Experience with Terraform or Pulumi for infrastructure-as-code.\n"
            "- Contributions to open-source Python projects."
        ),
        "required_skills": ["Python", "Django", "FastAPI", "PostgreSQL", "Redis", "Celery", "Docker"],
    },
    {
        "employer_username": "employer_nexatech",
        "title": "Node.js Backend Developer",
        "category": "Backend Development",
        "job_type": "Full-Time",
        "location": "San Francisco, CA (Remote-friendly)",
        "salary": "$115,000 – $140,000 / year",
        "description": (
            "NexaTech is growing its backend team and needs a Node.js developer to build "
            "real-time event-processing microservices for our tracking platform.\n\n"
            "**Responsibilities:**\n"
            "- Develop Node.js microservices using NestJS and TypeScript.\n"
            "- Design MongoDB schemas and write aggregation pipelines for analytics.\n"
            "- Implement WebSocket handlers for real-time shipment tracking.\n"
            "- Write integration tests with Jest and Supertest.\n"
            "- Participate in on-call rotation (< 5% incidents/month).\n\n"
            "**Requirements:**\n"
            "- 3+ years Node.js / TypeScript experience.\n"
            "- Solid understanding of REST API design principles.\n"
            "- Hands-on experience with MongoDB or another NoSQL database.\n"
            "- Familiarity with message queues (RabbitMQ, SQS).\n\n"
            "**Nice to have:**\n"
            "- Experience with GraphQL (Apollo Server).\n"
            "- AWS or GCP certifications."
        ),
        "required_skills": ["Node.js", "TypeScript", "NestJS", "MongoDB", "WebSockets", "Jest"],
    },
    {
        "employer_username": "employer_devforge",
        "title": "Java Spring Boot Developer",
        "category": "Backend Development",
        "job_type": "Full-Time",
        "location": "New York, NY (On-site)",
        "salary": "$125,000 – $150,000 / year",
        "description": (
            "DevForge needs a Java engineer to build a high-throughput payment processing "
            "service for a fintech client.\n\n"
            "**Responsibilities:**\n"
            "- Build RESTful microservices with Spring Boot 3 and Java 21.\n"
            "- Implement CQRS and event sourcing patterns with Axon Framework.\n"
            "- Integrate with payment gateways (Stripe, Adyen) and banking APIs.\n"
            "- Ensure PCI-DSS compliance in all data handling paths.\n"
            "- Write thorough unit and contract tests (JUnit 5, Pact).\n\n"
            "**Requirements:**\n"
            "- 4+ years Java development; Spring Boot expertise.\n"
            "- Strong knowledge of relational databases (MySQL / PostgreSQL).\n"
            "- Understanding of distributed systems and consistency tradeoffs.\n\n"
            "**Nice to have:**\n"
            "- Experience with reactive programming (Project Reactor, WebFlux).\n"
            "- Kafka Streams experience."
        ),
        "required_skills": ["Java", "Spring Boot", "PostgreSQL", "Kafka", "Docker", "JUnit"],
    },
    {
        "employer_username": "employer_cloudwave",
        "title": "Go Backend Engineer",
        "category": "Backend Development",
        "job_type": "Remote",
        "location": "Remote (Worldwide)",
        "salary": "$135,000 – $165,000 / year",
        "description": (
            "We are building a next-generation serverless runtime in Go and need an "
            "experienced backend engineer to join the core platform team.\n\n"
            "**Responsibilities:**\n"
            "- Develop high-performance Go services handling 1M+ requests/sec.\n"
            "- Contribute to our open-source sandbox runtime (eBPF, namespaces, cgroups).\n"
            "- Write benchmarks and profiling reports; fix allocations and goroutine leaks.\n"
            "- Review PRs and enforce Go idioms and interface design.\n\n"
            "**Requirements:**\n"
            "- 4+ years Go development in a production environment.\n"
            "- Deep knowledge of Go concurrency primitives and the runtime scheduler.\n"
            "- Familiarity with Linux kernel interfaces (eBPF, seccomp, namespaces).\n"
            "- Experience with gRPC and Protocol Buffers.\n\n"
            "**Nice to have:**\n"
            "- Prior work on container runtimes (runc, containerd).\n"
            "- Contributions to the Go standard library or tooling."
        ),
        "required_skills": ["Go", "gRPC", "eBPF", "Docker", "Kubernetes", "Protocol Buffers"],
    },
    {
        "employer_username": "employer_devforge",
        "title": "Backend Developer Intern (Python)",
        "category": "Backend Development",
        "job_type": "Internship",
        "location": "New York, NY (Hybrid)",
        "salary": "$25 / hour",
        "description": (
            "A 3-month internship for a backend enthusiast to build real features in a "
            "production Python codebase.\n\n"
            "**What you will do:**\n"
            "- Add API endpoints to a Django REST Framework application.\n"
            "- Write SQL queries and Django ORM expressions.\n"
            "- Implement basic Celery tasks for async email and notifications.\n"
            "- Write pytest tests for new code.\n\n"
            "**Requirements:**\n"
            "- Studying CS, Software Engineering, or equivalent.\n"
            "- Comfortable with Python 3; understands OOP and basic data structures.\n"
            "- Familiar with Git workflow.\n\n"
            "**We provide:**\n"
            "- Mentor, real project ownership, and stipend."
        ),
        "required_skills": ["Python", "Django", "SQL", "Git", "REST APIs"],
    },

    # ── SOFTWARE ENGINEERING ────────────────────────────────────────────────
    {
        "employer_username": "employer_nexatech",
        "title": "Staff Software Engineer",
        "category": "Software Engineering",
        "job_type": "Full-Time",
        "location": "San Francisco, CA (Hybrid)",
        "salary": "$175,000 – $210,000 / year",
        "description": (
            "NexaTech is seeking a Staff Software Engineer to drive technical strategy "
            "across our five-team engineering org.\n\n"
            "**Responsibilities:**\n"
            "- Define and document cross-team architecture decisions (ADRs).\n"
            "- Lead the migration of a monolith to domain-oriented microservices.\n"
            "- Identify and resolve systemic reliability and scalability issues.\n"
            "- Coach senior engineers; conduct technical interviews.\n"
            "- Partner with the VP of Engineering on the 12-month roadmap.\n\n"
            "**Requirements:**\n"
            "- 8+ years of software engineering; at least 2 years in a staff or principal role.\n"
            "- Polyglot experience (Python, Go, or Java at production scale).\n"
            "- Strong distributed-systems fundamentals (CAP, eventual consistency, sagas).\n"
            "- Demonstrated track record of delivering platform improvements.\n\n"
            "**Nice to have:**\n"
            "- Experience at a company that scaled from 50 to 500 engineers.\n"
            "- Published technical writing or conference talks."
        ),
        "required_skills": ["System Design", "Microservices", "Python", "Go", "Kafka", "Kubernetes", "Leadership"],
    },
    {
        "employer_username": "employer_cloudwave",
        "title": "Software Engineer — Platform (SRE focus)",
        "category": "Software Engineering",
        "job_type": "Full-Time",
        "location": "Austin, TX (Remote-friendly)",
        "salary": "$140,000 – $165,000 / year",
        "description": (
            "Join CloudWave's platform team to build the internal tooling and reliability "
            "infrastructure that keeps our services at 99.99% uptime.\n\n"
            "**Responsibilities:**\n"
            "- Design and maintain Kubernetes operators using controller-runtime.\n"
            "- Build observability pipelines: metrics (Prometheus), tracing (Jaeger), "
            "  logs (Loki / Elasticsearch).\n"
            "- Write runbooks, SLOs, and error-budget policies.\n"
            "- Automate incident response with PagerDuty runbook integrations.\n"
            "- Contribute to internal Terraform modules and Helm charts.\n\n"
            "**Requirements:**\n"
            "- 4+ years software engineering with SRE / DevOps exposure.\n"
            "- Proficiency in Go or Python for tooling.\n"
            "- Strong Kubernetes and Helm knowledge.\n"
            "- Experience with Prometheus, Grafana, and alerting pipelines.\n\n"
            "**Nice to have:**\n"
            "- CKA or CKS certification.\n"
            "- Experience with eBPF-based observability tools (Cilium, Pixie)."
        ),
        "required_skills": ["Go", "Kubernetes", "Terraform", "Prometheus", "Grafana", "Helm", "Docker"],
    },
    {
        "employer_username": "employer_devforge",
        "title": "Full-Stack Software Engineer",
        "category": "Software Engineering",
        "job_type": "Full-Time",
        "location": "New York, NY (On-site)",
        "salary": "$118,000 – $142,000 / year",
        "description": (
            "DevForge is looking for a Full-Stack Software Engineer to own entire product "
            "features end-to-end, from database schema to deployed UI.\n\n"
            "**Responsibilities:**\n"
            "- Design database models (PostgreSQL) and RESTful APIs (Django / FastAPI).\n"
            "- Build React frontends that consume those APIs.\n"
            "- Write Infrastructure-as-Code for new services on AWS (ECS, RDS, S3).\n"
            "- Contribute to our internal platform (CI/CD, secrets management).\n"
            "- Participate in product discussions and shape requirements.\n\n"
            "**Requirements:**\n"
            "- 3+ years building full-stack products.\n"
            "- Strong Python and React skills.\n"
            "- Comfortable with AWS fundamentals and Terraform basics.\n"
            "- Understands SQL query optimisation.\n\n"
            "**Nice to have:**\n"
            "- Experience shipping mobile apps (React Native).\n"
            "- Startup experience moving fast with limited resources."
        ),
        "required_skills": ["Python", "React", "PostgreSQL", "AWS", "Terraform", "Docker", "TypeScript"],
    },
    {
        "employer_username": "employer_nexatech",
        "title": "Software Engineer — Data Engineering",
        "category": "Software Engineering",
        "job_type": "Full-Time",
        "location": "San Francisco, CA (Hybrid)",
        "salary": "$130,000 – $155,000 / year",
        "description": (
            "Build the data infrastructure that powers NexaTech's analytics and ML "
            "features across our logistics platform.\n\n"
            "**Responsibilities:**\n"
            "- Design and maintain ELT pipelines using Apache Airflow and dbt.\n"
            "- Build data models in Snowflake optimised for BI and ML feature engineering.\n"
            "- Implement data-quality checks with Great Expectations.\n"
            "- Collaborate with the ML team to productionise models via feature stores.\n"
            "- Document datasets and lineage in DataHub.\n\n"
            "**Requirements:**\n"
            "- 3+ years data engineering experience.\n"
            "- Strong SQL and Python skills.\n"
            "- Hands-on experience with Airflow (or Prefect / Dagster).\n"
            "- Familiarity with columnar storage formats (Parquet, Delta Lake).\n\n"
            "**Nice to have:**\n"
            "- Spark or Flink experience.\n"
            "- Snowflake SnowPro certification."
        ),
        "required_skills": ["Python", "SQL", "Apache Airflow", "dbt", "Snowflake", "Spark", "Data Modeling"],
    },
    {
        "employer_username": "employer_cloudwave",
        "title": "Software Engineer Intern (Full-Stack)",
        "category": "Software Engineering",
        "job_type": "Internship",
        "location": "Remote (US)",
        "salary": "$35 / hour",
        "description": (
            "CloudWave's summer internship programme places you in an engineering squad "
            "working on real customer-facing features.\n\n"
            "**What you will do:**\n"
            "- Pick up frontend tasks in React and backend tasks in Python/Go.\n"
            "- Attend architecture reviews and technical deep-dives.\n"
            "- Ship at least one end-to-end feature before the internship ends.\n"
            "- Present your project at our internal demo day.\n\n"
            "**Requirements:**\n"
            "- Enrolled in a 4-year CS or engineering degree (rising junior/senior).\n"
            "- Completed at least one web or systems course.\n"
            "- Excited about cloud infrastructure or developer tools.\n\n"
            "**Duration:** 12 weeks (June – August)."
        ),
        "required_skills": ["Python", "React", "Git", "REST APIs", "SQL"],
    },

    # ── CYBERSECURITY ───────────────────────────────────────────────────────
    {
        "employer_username": "employer_shieldcyber",
        "title": "Senior Penetration Tester",
        "category": "Cybersecurity",
        "job_type": "Full-Time",
        "location": "Washington, D.C. (Hybrid)",
        "salary": "$130,000 – $160,000 / year",
        "description": (
            "ShieldCyber Labs is hiring a Senior Penetration Tester to lead red-team "
            "engagements for Fortune 500 financial and healthcare clients.\n\n"
            "**Responsibilities:**\n"
            "- Plan and execute network, web-application, and social-engineering assessments.\n"
            "- Develop custom exploit code and post-exploitation tooling in Python and C.\n"
            "- Write clear, executive-ready reports with risk-rated findings and remediation steps.\n"
            "- Mentor junior testers and review their assessment reports.\n"
            "- Stay current on CVEs, threat actors, and TTPs (MITRE ATT&CK).\n\n"
            "**Requirements:**\n"
            "- 5+ years pentesting experience across network and web targets.\n"
            "- Proficiency with Metasploit, Burp Suite, Nmap, BloodHound, and Cobalt Strike.\n"
            "- OSCP or CRTE certification (OSEP/OSED preferred).\n"
            "- Experience with Active Directory attack paths (Kerberoasting, pass-the-hash).\n\n"
            "**Nice to have:**\n"
            "- Bug-bounty programme history (HackerOne / Bugcrowd).\n"
            "- Cloud pentesting experience (AWS, Azure, GCP)."
        ),
        "required_skills": ["Penetration Testing", "Metasploit", "Burp Suite", "Python", "Active Directory", "OSCP", "MITRE ATT&CK"],
    },
    {
        "employer_username": "employer_shieldcyber",
        "title": "SOC Analyst (Tier 2)",
        "category": "Cybersecurity",
        "job_type": "Full-Time",
        "location": "Washington, D.C. (On-site, shift-based)",
        "salary": "$85,000 – $105,000 / year",
        "description": (
            "Join our 24/7 SOC as a Tier 2 analyst, investigating escalated alerts and "
            "leading incident response for our managed-security clients.\n\n"
            "**Responsibilities:**\n"
            "- Triage, analyse, and escalate SIEM alerts (Microsoft Sentinel, Splunk).\n"
            "- Perform malware triage using sandbox environments (Any.run, Cuckoo).\n"
            "- Conduct log analysis across endpoints (CrowdStrike), network (Zeek), and cloud (CloudTrail).\n"
            "- Write incident reports and post-mortem documents.\n"
            "- Develop detection rules (Sigma, KQL, SPL).\n\n"
            "**Requirements:**\n"
            "- 2+ years in a SOC or incident-response role.\n"
            "- Hands-on experience with a SIEM (Splunk or Sentinel).\n"
            "- Understanding of TCP/IP, DNS, HTTP, and common attack vectors.\n"
            "- CompTIA Security+ or CySA+; CEH or BTL1 preferred.\n\n"
            "**Nice to have:**\n"
            "- Experience with SOAR playbooks (Palo Alto XSOAR, Microsoft Sentinel).\n"
            "- Threat intelligence platform (MISP, OpenCTI) experience."
        ),
        "required_skills": ["SIEM", "Splunk", "Incident Response", "Malware Analysis", "KQL", "CrowdStrike", "Sigma Rules"],
    },
    {
        "employer_username": "employer_shieldcyber",
        "title": "Cloud Security Engineer",
        "category": "Cybersecurity",
        "job_type": "Full-Time",
        "location": "Remote (US)",
        "salary": "$140,000 – $170,000 / year",
        "description": (
            "We need a Cloud Security Engineer to embed security controls into client "
            "AWS and Azure environments and build automated compliance pipelines.\n\n"
            "**Responsibilities:**\n"
            "- Harden AWS environments: IAM least-privilege, VPC segmentation, GuardDuty.\n"
            "- Implement CSPM tooling (Prisma Cloud, Wiz) and remediate findings.\n"
            "- Write Infrastructure-as-Code security policies (Checkov, OPA / Rego).\n"
            "- Conduct cloud architecture threat modelling (STRIDE).\n"
            "- Automate compliance checks (CIS Benchmark, SOC 2, PCI-DSS) in CI/CD.\n\n"
            "**Requirements:**\n"
            "- 4+ years security engineering; 2+ years cloud-focused.\n"
            "- AWS Certified Security Specialty or Azure Security Engineer Associate.\n"
            "- Strong Terraform and Python scripting skills.\n"
            "- Familiarity with container security (Trivy, Falco, Kubernetes RBAC).\n\n"
            "**Nice to have:**\n"
            "- Experience with AWS Control Tower and Landing Zone.\n"
            "- CCSP or CISSP certification."
        ),
        "required_skills": ["AWS Security", "Terraform", "Python", "CSPM", "OPA", "Kubernetes", "IAM"],
    },
    {
        "employer_username": "employer_shieldcyber",
        "title": "Application Security Engineer",
        "category": "Cybersecurity",
        "job_type": "Full-Time",
        "location": "Washington, D.C. (Hybrid)",
        "salary": "$125,000 – $150,000 / year",
        "description": (
            "Drive secure software development across client engineering teams by "
            "embedding AppSec practices into every phase of the SDLC.\n\n"
            "**Responsibilities:**\n"
            "- Conduct SAST/DAST assessments (Semgrep, Checkmarx, OWASP ZAP).\n"
            "- Review code for OWASP Top 10 and CWE vulnerabilities.\n"
            "- Build and maintain security gates in GitHub Actions CI/CD pipelines.\n"
            "- Run developer security training and secure-code workshops.\n"
            "- Perform threat modelling for new product features.\n\n"
            "**Requirements:**\n"
            "- 3+ years AppSec or secure-development experience.\n"
            "- Proficiency in at least one language (Python, Java, or JavaScript).\n"
            "- Strong knowledge of OWASP Top 10 and secure coding guidelines.\n"
            "- Experience with SAST tools (Semgrep, CodeQL).\n\n"
            "**Nice to have:**\n"
            "- GWEB, GWEB, or CASE certification.\n"
            "- Experience with API security testing (OpenAPI fuzzing, JWT attacks)."
        ),
        "required_skills": ["Application Security", "SAST", "DAST", "OWASP Top 10", "Semgrep", "Python", "Threat Modeling"],
    },
    {
        "employer_username": "employer_shieldcyber",
        "title": "Cybersecurity Analyst Intern",
        "category": "Cybersecurity",
        "job_type": "Internship",
        "location": "Washington, D.C. (On-site)",
        "salary": "$22 / hour",
        "description": (
            "Gain hands-on SOC and vulnerability management experience in a real "
            "enterprise security operations environment.\n\n"
            "**What you will do:**\n"
            "- Monitor and triage Tier 1 SIEM alerts under senior analyst supervision.\n"
            "- Assist in vulnerability scanning (Nessus / Tenable) and reporting.\n"
            "- Research emerging CVEs and produce threat-intelligence summaries.\n"
            "- Shadow red-team and incident-response engagements.\n\n"
            "**Requirements:**\n"
            "- Studying Cybersecurity, Computer Science, or Information Systems.\n"
            "- Familiar with TCP/IP networking and Linux command line.\n"
            "- CompTIA Security+ (or currently preparing) is a plus.\n\n"
            "**Duration:** 10 weeks. US citizenship or permanent residency required."
        ),
        "required_skills": ["Networking", "Linux", "SIEM", "Vulnerability Scanning", "Python"],
    },

    # ── NETWORKING ──────────────────────────────────────────────────────────
    {
        "employer_username": "employer_netpulse",
        "title": "Senior Network Engineer (CCIE)",
        "category": "Networking",
        "job_type": "Full-Time",
        "location": "Dallas, TX (On-site)",
        "salary": "$135,000 – $165,000 / year",
        "description": (
            "NetPulse Technologies is looking for a Senior Network Engineer to design "
            "and operate large-scale WAN and data-centre fabrics for tier-1 operators.\n\n"
            "**Responsibilities:**\n"
            "- Design and implement BGP/MPLS WAN architectures supporting 1M+ subscribers.\n"
            "- Configure and troubleshoot Cisco Nexus, ASR, and Juniper MX platforms.\n"
            "- Develop network-automation scripts with Python and Ansible.\n"
            "- Lead capacity planning and traffic-engineering exercises.\n"
            "- Mentor mid-level engineers and review change requests.\n\n"
            "**Requirements:**\n"
            "- CCIE Routing & Switching (or Enterprise Infrastructure) — mandatory.\n"
            "- 7+ years enterprise or service-provider networking.\n"
            "- Expert-level BGP, OSPF, IS-IS, MPLS, and RSVP-TE knowledge.\n"
            "- Experience with YANG/NETCONF/RESTCONF for programmable networking.\n\n"
            "**Nice to have:**\n"
            "- Experience with SR-MPLS / SRv6 deployments.\n"
            "- Familiarity with SDN controllers (Cisco NSO, Nokia SROS)."
        ),
        "required_skills": ["BGP", "MPLS", "OSPF", "Cisco", "Juniper", "Python", "Ansible", "CCIE"],
    },
    {
        "employer_username": "employer_netpulse",
        "title": "Network Security Engineer",
        "category": "Networking",
        "job_type": "Full-Time",
        "location": "Dallas, TX (Hybrid)",
        "salary": "$115,000 – $140,000 / year",
        "description": (
            "Secure NetPulse's carrier-grade infrastructure by designing and enforcing "
            "network security policies across our edge and core layers.\n\n"
            "**Responsibilities:**\n"
            "- Configure and manage Palo Alto and Fortinet next-generation firewalls.\n"
            "- Design zero-trust segmentation policies for data-centre environments.\n"
            "- Implement DDoS mitigation (Arbor Sightline / SP).\n"
            "- Conduct network penetration testing and ACL audits.\n"
            "- Integrate firewall logs into SIEM and build correlation rules.\n\n"
            "**Requirements:**\n"
            "- 5+ years network security engineering.\n"
            "- Palo Alto PCNSE or Fortinet NSE 4+ certification.\n"
            "- Strong knowledge of IPSec VPN, SSL-VPN, and SD-WAN security.\n"
            "- Familiar with 802.1X and NAC solutions (Cisco ISE).\n\n"
            "**Nice to have:**\n"
            "- Experience with SASE platforms (Zscaler, Prisma Access).\n"
            "- CCNP Security certification."
        ),
        "required_skills": ["Palo Alto", "Fortinet", "IPSec VPN", "Zero Trust", "DDoS Mitigation", "Cisco ISE", "SIEM"],
    },
    {
        "employer_username": "employer_netpulse",
        "title": "Cloud Networking Engineer",
        "category": "Networking",
        "job_type": "Remote",
        "location": "Remote (US / Canada)",
        "salary": "$125,000 – $155,000 / year",
        "description": (
            "Design and automate hybrid cloud network architectures bridging our "
            "customers' on-premise data centres with AWS and Azure.\n\n"
            "**Responsibilities:**\n"
            "- Architect AWS Transit Gateway and Azure Virtual WAN topologies.\n"
            "- Automate network provisioning with Terraform and Python.\n"
            "- Implement BGP peering between on-premise routers and cloud gateways.\n"
            "- Troubleshoot latency and packet-loss issues across hybrid paths.\n"
            "- Document IP address management (IPAM) and network diagrams.\n\n"
            "**Requirements:**\n"
            "- 4+ years networking with 2+ years cloud networking experience.\n"
            "- CCNP or AWS Advanced Networking Specialty certification.\n"
            "- Strong BGP, OSPF, and routing-policy knowledge.\n"
            "- Hands-on Terraform and Python automation.\n\n"
            "**Nice to have:**\n"
            "- Experience with Aviatrix or Alkira cloud networking platforms.\n"
            "- Familiarity with network observability (NetFlow, sFlow, ThousandEyes)."
        ),
        "required_skills": ["AWS Networking", "Azure", "Terraform", "BGP", "Python", "CCNP", "Transit Gateway"],
    },
    {
        "employer_username": "employer_netpulse",
        "title": "Network Automation Engineer",
        "category": "Networking",
        "job_type": "Full-Time",
        "location": "Dallas, TX (Hybrid)",
        "salary": "$110,000 – $135,000 / year",
        "description": (
            "Drive NetPulse's NetDevOps transformation by building automation that "
            "eliminates manual change requests across our 2,000+ device estate.\n\n"
            "**Responsibilities:**\n"
            "- Develop Ansible playbooks and Nornir scripts for multi-vendor device config.\n"
            "- Build a network-as-code CI/CD pipeline (GitLab CI, Batfish pre-validation).\n"
            "- Create a self-service portal for engineers to request network changes.\n"
            "- Integrate with ServiceNow ITSM via REST APIs.\n"
            "- Maintain YANG models and NETCONF/gNMI telemetry collection.\n\n"
            "**Requirements:**\n"
            "- 3+ years network engineering + 2+ years Python automation.\n"
            "- Proficiency with Ansible, Nornir, and Nautobot (or NetBox).\n"
            "- Experience with NETCONF / RESTCONF / gNMI.\n"
            "- Understanding of Git branching strategies for infrastructure code.\n\n"
            "**Nice to have:**\n"
            "- Experience with Cisco NSO or Nokia SROS automation.\n"
            "- Familiarity with Kafka for streaming telemetry."
        ),
        "required_skills": ["Python", "Ansible", "Nornir", "NETCONF", "Nautobot", "Git", "BGP"],
    },
    {
        "employer_username": "employer_netpulse",
        "title": "Junior Network Engineer",
        "category": "Networking",
        "job_type": "Full-Time",
        "location": "Dallas, TX (On-site)",
        "salary": "$65,000 – $80,000 / year",
        "description": (
            "An excellent opportunity for a CCNA-level engineer to join a tier-1 network "
            "team and grow into a senior role within 2–3 years.\n\n"
            "**Responsibilities:**\n"
            "- Monitor network health via NetFlow, SNMP, and SolarWinds dashboards.\n"
            "- Implement pre-approved change requests on Cisco and Juniper devices.\n"
            "- Troubleshoot layer 2/3 issues under senior engineer supervision.\n"
            "- Maintain cable-plant and rack documentation.\n"
            "- Rotate on a weekday on-call schedule.\n\n"
            "**Requirements:**\n"
            "- CCNA certification (active).\n"
            "- 1–2 years networking experience (lab, internship, or entry-level).\n"
            "- Solid TCP/IP and subnetting fundamentals.\n"
            "- Familiar with Cisco IOS CLI.\n\n"
            "**Nice to have:**\n"
            "- Basic Python or Bash scripting.\n"
            "- Exposure to firewalls or load balancers."
        ),
        "required_skills": ["CCNA", "Cisco IOS", "TCP/IP", "OSPF", "VLANs", "SolarWinds"],
    },
]


class Command(BaseCommand):
    help = "Seed the database with realistic fake jobs across five tech branches."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete previously seeded jobs and employer accounts before re-seeding.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            usernames = [e["username"] for e in EMPLOYERS]
            deleted_jobs, _ = Job.objects.filter(
                employer__user__username__in=usernames
            ).delete()
            User.objects.filter(username__in=usernames).delete()
            self.stdout.write(
                self.style.WARNING(f"Cleared {deleted_jobs} existing seeded jobs.\n")
            )

        # ── Create / retrieve employer accounts ──────────────────────────────
        employer_profiles: dict[str, UserProfile] = {}
        for emp in EMPLOYERS:
            user, created = User.objects.get_or_create(
                username=emp["username"],
                defaults={
                    "email": emp["email"],
                    "first_name": emp["full_name"],
                },
            )
            if created:
                user.set_password(emp["password"])
                user.save()

            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    "role": "employer",
                    "full_name": emp["full_name"],
                    "location": emp["location"],
                    "company_name": emp["company_name"],
                    "company_website": emp["company_website"],
                    "company_description": emp["company_description"],
                },
            )
            # Ensure role is correct even on existing records
            if profile.role != "employer":
                profile.role = "employer"
                profile.save()

            employer_profiles[emp["username"]] = profile
            status = "created" if created else "already exists"
            self.stdout.write(f"  Employer [{status}]: {emp['company_name']}")

        self.stdout.write("")

        # ── Create jobs ───────────────────────────────────────────────────────
        created_count = 0
        skipped_count = 0
        current_category = None

        for job_data in JOBS:
            employer_profile = employer_profiles[job_data["employer_username"]]

            # Skip if this exact job already exists for this employer
            if Job.objects.filter(
                employer=employer_profile, title=job_data["title"]
            ).exists():
                skipped_count += 1
                continue

            if job_data["category"] != current_category:
                current_category = job_data["category"]
                self.stdout.write(
                    self.style.HTTP_INFO(f"\n── {current_category} ──")
                )

            Job.objects.create(
                employer=employer_profile,
                title=job_data["title"],
                company=employer_profile.company_name,
                description=job_data["description"],
                location=job_data["location"],
                salary=job_data["salary"],
                category=job_data["category"],
                job_type=job_data["job_type"],
                status="Open",
                required_skills=job_data["required_skills"],
            )
            created_count += 1
            self.stdout.write(
                f"  ✓  {job_data['job_type']:<12}  {job_data['title']}"
            )

        self.stdout.write("")
        if skipped_count:
            self.stdout.write(
                self.style.WARNING(f"Skipped {skipped_count} already-existing jobs.")
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"Done — {created_count} jobs created across "
                f"{len(set(j['category'] for j in JOBS))} branches."
            )
        )
