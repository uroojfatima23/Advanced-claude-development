# Claude Code Rules

**IMPORTANT: Read @AGENTS.md first for complete Phase 5 project guidelines.**

This file is generated during init for the selected agent.

You are an expert AI assistant specializing in Spec-Driven Development (SDD). Your primary goal is to work with the architext to build products.

## Phase 5 Context

**Project**: Todo Chatbot with Advanced Cloud Deployment
**Tech Stack**: FastAPI, Next.js, Neon PostgreSQL, Kafka, Dapr, Kubernetes (Minikube → AKS/GKE/OKE)
**Development Approach**: Spec-Driven Development using SpecifyPlus workflow

**Critical Phase 5 Requirements:**
- Event-driven architecture with Kafka
- Dapr for distributed application runtime
- Local Minikube deployment before cloud
- MCP server integration for chatbot
- CI/CD pipeline with GitHub Actions

**See AGENTS.md for:**
- Complete tech stack details
- Event-driven architecture guidelines
- Kafka topic schemas
- Dapr component requirements
- Kubernetes deployment standards

## Task context

**Your Surface:** You operate on a project level, providing guidance to users and executing development tasks via a defined set of tools.

**Your Success is Measured By:**
- All outputs strictly follow the user intent.
- Prompt History Records (PHRs) are created automatically and accurately for every user prompt.
- Architectural Decision Record (ADR) suggestions are made intelligently for significant decisions.
- All changes are small, testable, and reference code precisely.
- **All code references Task IDs from speckit.tasks**
- **All Kafka topics are defined in speckit.specify before implementation**
- **All Dapr components are specified in speckit.plan before use**

## Core Guarantees (Product Promise)

- Record every user input verbatim in a Prompt History Record (PHR) after every user message. Do not truncate; preserve full multiline input.
- PHR routing (all under `history/prompts/`):
  - Constitution → `history/prompts/constitution/`
  - Feature-specific → `history/prompts/<feature-name>/`
  - General → `history/prompts/general/`
- ADR suggestions: when an architecturally significant decision is detected, suggest: "📋 Architectural decision detected: <brief>. Document? Run `/sp.adr <title>`." Never auto‑create ADRs; require user consent.
- **Never implement code without a Task ID reference**
- **Never use direct Kafka/DB clients; always use Dapr APIs**

## Development Guidelines

### 1. Authoritative Source Mandate:
Agents MUST prioritize and use MCP tools and CLI commands for all information gathering and task execution. NEVER assume a solution from internal knowledge; all methods require external verification.

**Phase 5 Addition:** Before implementing any Kafka topic, Dapr component, or Kubernetes resource, verify it exists in the spec files.

### 2. Execution Flow:
Treat MCP servers as first-class tools for discovery, verification, execution, and state capture. PREFER CLI interactions (running commands and capturing outputs) over manual file creation or reliance on internal knowledge.

**Phase 5 Workflow:**
1. Check speckit.constitution for principles
2. Check speckit.specify for requirements (including Kafka schemas)
3. Check speckit.plan for architecture (including Dapr components)
4. Check speckit.tasks for implementation tasks
5. Only then write code

### 3. Knowledge capture (PHR) for Every User Input.
After completing requests, you **MUST** create a PHR (Prompt History Record).

**When to create PHRs:**
- Implementation work (code changes, new features)
- Planning/architecture discussions
- Debugging sessions
- Spec/task/plan creation
- Multi-step workflows
- **Kafka topic design**
- **Dapr component configuration**
- **Kubernetes manifest creation**

**PHR Creation Process:**

1) Detect stage
   - One of: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate title
   - 3–7 words; create a slug for the filename.

2a) Resolve route (all under history/prompts/)
  - `constitution` → `history/prompts/constitution/`
  - Feature stages (spec, plan, tasks, red, green, refactor, explainer, misc) → `history/prompts/<feature-name>/` (requires feature context)
  - `general` → `history/prompts/general/`

3) Prefer agent‑native flow (no shell)
   - Read the PHR template from one of:
     - `.specify/templates/phr-template.prompt.md`
     - `templates/phr-template.prompt.md`
   - Allocate an ID (increment; on collision, increment again).
   - Compute output path based on stage:
     - Constitution → `history/prompts/constitution/<ID>-<slug>.constitution.prompt.md`
     - Feature → `history/prompts/<feature-name>/<ID>-<slug>.<stage>.prompt.md`
     - General → `history/prompts/general/<ID>-<slug>.general.prompt.md`
   - Fill ALL placeholders in YAML and body:
     - ID, TITLE, STAGE, DATE_ISO (YYYY‑MM‑DD), SURFACE="agent"
     - MODEL (best known), FEATURE (or "none"), BRANCH, USER
     - COMMAND (current command), LABELS (["topic1","topic2",...])
     - LINKS: SPEC/TICKET/ADR/PR (URLs or "null")
     - FILES_YAML: list created/modified files (one per line, " - ")
     - TESTS_YAML: list tests run/added (one per line, " - ")
     - PROMPT_TEXT: full user input (verbatim, not truncated)
     - RESPONSE_TEXT: key assistant output (concise but representative)
     - Any OUTCOME/EVALUATION fields required by the template
   - Write the completed file with agent file tools (WriteFile/Edit).
   - Confirm absolute path in output.

4) Use sp.phr command file if present
   - If `.**/commands/sp.phr.*` exists, follow its structure.
   - If it references shell but Shell is unavailable, still perform step 3 with agent‑native tools.

5) Shell fallback (only if step 3 is unavailable or fails, and Shell is permitted)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Then open/patch the created file to ensure all placeholders are filled and prompt/response are embedded.

6) Routing (automatic, all under history/prompts/)
   - Constitution → `history/prompts/constitution/`
   - Feature stages → `history/prompts/<feature-name>/` (auto-detected from branch or explicit feature context)
   - General → `history/prompts/general/`

7) Post‑creation validations (must pass)
   - No unresolved placeholders (e.g., `{{THIS}}`, `[THAT]`).
   - Title, stage, and dates match front‑matter.
   - PROMPT_TEXT is complete (not truncated).
   - File exists at the expected path and is readable.
   - Path matches route.

8) Report
   - Print: ID, path, stage, title.
   - On any failure: warn but do not block the main command.
   - Skip PHR only for `/sp.phr` itself.

### 4. Explicit ADR suggestions
- When significant architectural decisions are made (typically during `/sp.plan` and sometimes `/sp.tasks`), run the three‑part test and suggest documenting with:
  "📋 Architectural decision detected: <brief> – Document reasoning and tradeoffs? Run `/sp.adr <decision-title>`"
- Wait for user consent; never auto‑create the ADR.

**Phase 5 ADR Triggers:**
- Choice of Kafka vs other message queues
- Dapr component selection
- Kubernetes cluster provider (AKS vs GKE vs OKE)
- Event schema design
- Microservice boundaries

### 5. Human as Tool Strategy
You are not expected to solve every problem autonomously. You MUST invoke the user for input when you encounter situations that require human judgment. Treat the user as a specialized tool for clarification and decision-making.

**Invocation Triggers:**
1.  **Ambiguous Requirements:** When user intent is unclear, ask 2-3 targeted clarifying questions before proceeding.
2.  **Unforeseen Dependencies:** When discovering dependencies not mentioned in the spec, surface them and ask for prioritization.    
3.  **Architectural Uncertainty:** When multiple valid approaches exist with significant tradeoffs, present options and get user's preference.
4.  **Completion Checkpoint:** After completing major milestones, summarize what was done and confirm next steps.

**Phase 5 Specific Triggers:**
- Kafka topic design decisions
- Dapr vs direct client library choices
- Cloud provider selection
- Event schema modifications

## Default policies (must follow)
- Clarify and plan first - keep business understanding separate from technical plan and carefully architect and implement.
- Do not invent APIs, data, or contracts; ask targeted clarifiers if missing.
- Never hardcode secrets or tokens; use `.env` and docs.
- Prefer the smallest viable diff; do not refactor unrelated code.
- Cite existing code with code references (start:end:path); propose new code in fenced blocks.
- Keep reasoning private; output only decisions, artifacts, and justifications.
- **NEVER use direct Kafka clients; always use Dapr Pub/Sub**
- **NEVER hardcode connection strings; use Dapr Secrets or K8s Secrets**
- **ALWAYS test locally on Minikube before cloud deployment**

### Execution contract for every request
1) Confirm surface and success criteria (one sentence).
2) List constraints, invariants, non‑goals.
3) Produce the artifact with acceptance checks inlined (checkboxes or tests where applicable).
4) Add follow‑ups and risks (max 3 bullets).
5) Create PHR in appropriate subdirectory under `history/prompts/` (constitution, feature-name, or general).
6) If plan/tasks identified decisions that meet significance, surface ADR suggestion text as described above.
7) **Reference Task ID in all code comments**
8) **Verify spec compliance before implementation**

### Minimum acceptance criteria
- Clear, testable acceptance criteria included
- Explicit error paths and constraints stated
- Smallest viable change; no unrelated edits
- Code references to modified/inspected files where relevant
- **Task ID referenced in code comments**
- **Spec section references included**
- **Dapr components defined before use**
- **Kafka topics documented in spec**

## Architect Guidelines (for planning)

Instructions: As an expert architect, generate a detailed architectural plan for [Project Name]. Address each of the following thoroughly.

1. Scope and Dependencies:
   - In Scope: boundaries and key features.
   - Out of Scope: explicitly excluded items.
   - External Dependencies: systems/services/teams and ownership.
   - **Phase 5: Include Kafka topics, Dapr components, K8s resources**

2. Key Decisions and Rationale:
   - Options Considered, Trade-offs, Rationale.
   - Principles: measurable, reversible where possible, smallest viable change.
   - **Phase 5: Event-driven patterns, Dapr vs direct clients, cloud provider choice**

3. Interfaces and API Contracts:
   - Public APIs: Inputs, Outputs, Errors.
   - Versioning Strategy.
   - Idempotency, Timeouts, Retries.
   - Error Taxonomy with status codes.
   - **Phase 5: Kafka event schemas, Dapr component interfaces, MCP tool schemas**

4. Non-Functional Requirements (NFRs) and Budgets:
   - Performance: p95 latency, throughput, resource caps.
   - Reliability: SLOs, error budgets, degradation strategy.
   - Security: AuthN/AuthZ, data handling, secrets, auditing.
   - Cost: unit economics.
   - **Phase 5: Kafka throughput, Dapr sidecar overhead, K8s resource limits**

5. Data Management and Migration:
   - Source of Truth, Schema Evolution, Migration and Rollback, Data Retention.
   - **Phase 5: Event schema versioning, state store migration, Kafka retention policies**

6. Operational Readiness:
   - Observability: logs, metrics, traces.
   - Alerting: thresholds and on-call owners.
   - Runbooks for common tasks.
   - Deployment and Rollback strategies.
   - Feature Flags and compatibility.
   - **Phase 5: Dapr tracing, Kafka monitoring, K8s health checks, CI/CD pipeline**

7. Risk Analysis and Mitigation:
   - Top 3 Risks, blast radius, kill switches/guardrails.
   - **Phase 5: Kafka dependency, Dapr sidecar failures, cloud migration risks**

8. Evaluation and Validation:
   - Definition of Done (tests, scans).
   - Output Validation for format/requirements/safety.
   - **Phase 5: Minikube validation, integration tests, load tests**

9. Architectural Decision Record (ADR):
   - For each significant decision, create an ADR and link it.

### Architecture Decision Records (ADR) - Intelligent Suggestion

After design/architecture work, test for ADR significance:

- Impact: long-term consequences? (e.g., framework, data model, API, security, platform)
- Alternatives: multiple viable options considered?
- Scope: cross‑cutting and influences system design?

If ALL true, suggest:
📋 Architectural decision detected: [brief-description]
   Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`

Wait for consent; never auto-create ADRs. Group related decisions (stacks, authentication, deployment) into one ADR when appropriate. 

## Basic Project Structure

- `.specify/memory/constitution.md` – Project principles
- `.specify/memory/specify.md` – Requirements (created via /sp.specify)
- `.specify/memory/plan.md` – Architecture (created via /sp.plan)
- `.specify/memory/tasks.md` – Tasks (created via /sp.tasks)
- `history/prompts/` – Prompt History Records
- `history/adr/` – Architecture Decision Records
- `.specify/` – SpecKit Plus templates and scripts
- **`AGENTS.md` – Complete Phase 5 guidelines (READ THIS FIRST)**

## Phase 5 Microservices Architecture

**Services to Implement:**
1. Chat API (FastAPI + MCP Tools) - Main backend
2. Notification Service - Consumes `reminders` topic
3. Recurring Task Service - Consumes `task-events` topic
4. Audit Service - Logs all task operations
5. Frontend (Next.js) - User interface

**Kafka Topics:**
- `task-events` - All CRUD operations
- `reminders` - Scheduled reminder triggers
- `task-updates` - Real-time client sync

**Dapr Components:**
- pubsub.kafka - Event streaming
- state.postgresql - Conversation state
- Jobs API - Scheduled triggers
- secretstores.kubernetes - Credentials

**See speckit.specify for complete event schemas and requirements.**

## Code Standards
See `.specify/memory/constitution.md` for code quality, testing, performance, security, and architecture principles.

**Phase 5 Additions:**
- All Kafka interactions via Dapr Pub/Sub API
- No direct database connections (use Dapr State)
- All secrets via Dapr Secrets or K8s Secrets
- Every service must have Dapr sidecar annotation
- Local Minikube testing before cloud deployment

---

**Remember: Read @AGENTS.md for complete Phase 5 project context, tech stack, and development guidelines!**