# Todo Chatbot Kubernetes - Phase 5 Constitution

## Core Principles

### I. Event-Driven Architecture (NON-NEGOTIABLE)

**Principle**: All inter-service communication MUST be event-driven through Kafka.

**Rules**:
- Every task operation (create, update, complete, delete) publishes an event to `task-events` topic
- Services communicate through events, not direct API calls
- Event schemas must be defined in `speckit.specify` before implementation
- All events must include: `event_type`, `task_id`, `user_id`, `timestamp`
- No synchronous dependencies between microservices

**Benefits**:
- Loose coupling between services
- Independent scalability
- Complete audit trail
- Real-time sync across clients

**Enforcement**:
- Code review must verify no direct service-to-service HTTP calls
- All Kafka topics must be documented in spec before use

---

### II. Dapr Abstraction Layer (MANDATORY)

**Principle**: Never use direct client libraries for infrastructure; always use Dapr APIs.

**What This Means**:

❌ **FORBIDDEN**:
```python
# NO direct Kafka client
from kafka import KafkaProducer
producer.send("task-events", value=event)

# NO direct database connection
from sqlmodel import Session
session.add(Message(...))

# NO hardcoded secrets
api_key = "sk-1234567890"
```

✅ **REQUIRED**:
```python
# YES - Dapr Pub/Sub
await httpx.post(
    "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
    json=event
)

# YES - Dapr State
await httpx.post(
    "http://localhost:3500/v1.0/state/statestore",
    json=[{"key": f"conv-{id}", "value": data}]
)

# YES - Dapr Secrets
response = await httpx.get(
    "http://localhost:3500/v1.0/secrets/kubernetes-secrets/openai-api-key"
)
```

**Why**:
- Swap infrastructure (Kafka → RabbitMQ) with config change, not code change
- Consistent API across all services
- Built-in retries, circuit breakers, observability

**Dapr Components Required**:
- `pubsub.kafka` - Event streaming
- `state.postgresql` - State management
- `secretstores.kubernetes` - Secrets management
- Dapr Jobs API - Scheduled triggers (not cron bindings)

**Enforcement**:
- No infrastructure client libraries in `requirements.txt`
- All Dapr components must be defined in `speckit.plan` before use

---

### III. Minikube-First Deployment (NON-NEGOTIABLE)

**Principle**: Cloud deployment is FORBIDDEN until local Minikube deployment succeeds.

**Deployment Sequence**:
1. ✅ Develop locally with Docker Compose
2. ✅ Deploy to Minikube with Dapr
3. ✅ Verify all services work in K8s locally
4. ✅ Set up CI/CD pipeline
5. ✅ THEN deploy to cloud (AKS/GKE/OKE)

**Minikube Validation Checklist**:
- [ ] All pods running and healthy
- [ ] Dapr sidecars injected
- [ ] Kafka topics created and accessible
- [ ] Services can publish/consume events
- [ ] State management working
- [ ] Secrets mounted correctly
- [ ] Health checks passing
- [ ] End-to-end user flow works

**Why**:
- Catch K8s issues early (free, fast feedback)
- No cloud costs during development
- Reproducible across team

**Enforcement**:
- CI/CD pipeline blocks cloud deployment without Minikube success proof
- `README.md` must include Minikube setup instructions

---

### IV. Spec-Driven Development (STRICT)

**Principle**: No code is written until the spec is complete and approved.

**Workflow** (Constitution → Specify → Plan → Tasks → Implement):

```
/sp.constitution → Define principles (this file)
/sp.specify      → Define WHAT (requirements, event schemas, acceptance criteria)
/sp.plan         → Define HOW (architecture, Dapr components, K8s resources)
/sp.tasks        → Define BREAKDOWN (atomic, testable tasks with IDs)
/sp.implement    → Write code (only what tasks authorize)
```

**Rules**:
- Every code file MUST reference a Task ID in comments
- Every Kafka topic MUST be in `speckit.specify` before implementation
- Every Dapr component MUST be in `speckit.plan` before deployment
- Every feature MUST have acceptance criteria before coding

**Example Code Comment**:
```python
# [Task]: T-001
# [From]: speckit.specify §2.1, speckit.plan §3.4
# [Purpose]: Publish task-created event to Kafka via Dapr
```

**Why**:
- Prevents "vibe coding" and technical debt
- Ensures alignment across agents
- Creates audit trail

**Enforcement**:
- Pull requests must link to spec sections
- Code review checks for Task ID references

---

### V. Kubernetes Best Practices

**Principle**: All K8s resources must follow production-grade standards.

**Required for Every Deployment**:

**1. Resource Limits** (MANDATORY):
```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

**2. Health Checks** (MANDATORY):
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

**3. Dapr Sidecar Annotations** (MANDATORY):
```yaml
annotations:
  dapr.io/enabled: "true"
  dapr.io/app-id: "backend-service"
  dapr.io/app-port: "8000"
```

**4. ConfigMaps for Configuration**:
- No hardcoded values in deployment manifests
- Environment-specific config in ConfigMaps

**5. Secrets for Sensitive Data**:
- API keys, DB passwords, tokens in Kubernetes Secrets
- Never commit secrets to Git

**Why**:
- Reliability in production
- Easier debugging
- Scalability

**Enforcement**:
- Kubernetes manifest linting in CI/CD
- Code review checks for resource limits and health checks

---

### VI. Test-First (NON-NEGOTIABLE)

**Principle**: Tests must be written before implementation.

**Test Categories**:

**1. Unit Tests** (Every function):
```python
def test_publish_task_event():
    # Given: A task creation event
    # When: Publishing to Dapr
    # Then: Event sent to task-events topic
    pass
```

**2. Integration Tests** (Service boundaries):
- Test Dapr Pub/Sub integration
- Test Dapr State Store operations
- Test MCP tool invocations

**3. End-to-End Tests** (User flows):
- Create task → Event published → Notification triggered
- Recurring task completed → Next occurrence created

**Coverage Requirements**:
- Minimum 80% code coverage
- 100% coverage for event publishers/consumers

**Why**:
- Prevents regressions
- Documents expected behavior
- Enables refactoring

**Enforcement**:
- CI/CD blocks merge if coverage < 80%
- TDD cycle: Red → Green → Refactor

---

### VII. Observability (MANDATORY)

**Principle**: Every service must be observable.

**Required**:

**1. Structured Logging**:
```python
logger.info(
    "task_created",
    extra={
        "task_id": task.id,
        "user_id": user.id,
        "event_type": "created"
    }
)
```

**2. Distributed Tracing** (Dapr built-in):
- Correlation IDs across services
- Trace events through Kafka

**3. Metrics** (Prometheus format):
- Task creation rate
- Event processing latency
- Dapr sidecar health

**4. Health Endpoints** (MANDATORY):
```python
@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/ready")
def ready():
    # Check Dapr sidecar
    # Check Kafka connectivity
    return {"status": "ready"}
```

**Why**:
- Debug production issues
- Monitor performance
- Detect failures early

**Enforcement**:
- Code review checks for logging
- Health endpoints required for K8s deployment

---

### VIII. Security (NON-NEGOTIABLE)

**Principle**: Security is a first-class concern.

**Rules**:

**1. No Secrets in Code or Git**:
- Use Dapr Secrets or Kubernetes Secrets
- Use `.env.example` with dummy values, never `.env`

**2. Input Validation**:
- Validate all user inputs
- Sanitize before publishing to Kafka

**3. Authentication/Authorization**:
- All API endpoints require authentication
- User can only access their own tasks

**4. Secure Communication**:
- TLS for external APIs
- mTLS between services (Dapr provides this)

**5. Dependency Scanning**:
- Dependabot alerts enabled
- Regular security audits

**Why**:
- Protect user data
- Prevent vulnerabilities
- Compliance

**Enforcement**:
- Git hooks prevent committing secrets
- CI/CD includes security scanning

---

### IX. Simplicity and YAGNI

**Principle**: Start simple. You Aren't Gonna Need It.

**Rules**:
- Implement only what's in the spec
- No premature optimization
- Smallest viable change
- Refactor only when needed

**Why**:
- Faster iteration
- Easier maintenance
- Less technical debt

---

### X. Documentation (REQUIRED)

**Principle**: Code is not done until it's documented.

**Required Documentation**:

**1. README.md** (Project level):
- Setup instructions (local + Minikube + cloud)
- Architecture diagram
- API documentation
- Environment variables

**2. Architecture Decision Records** (ADRs):
- Why Kafka over alternatives?
- Why Dapr over direct clients?
- Why AKS/GKE/OKE?

**3. Code Comments**:
- Why, not what (code shows what)
- Complex logic explained
- Task ID references

**4. API Documentation**:
- OpenAPI/Swagger for REST APIs
- MCP tool schemas documented

**Why**:
- Onboarding new developers
- Future maintenance
- Knowledge transfer

---

## Technology Stack

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Database**: Neon PostgreSQL (serverless)
- **Message Queue**: Kafka (Redpanda Cloud or Strimzi self-hosted)
- **Service Mesh**: Dapr
- **LLM Integration**: MCP (Model Context Protocol)

### Frontend
- **Framework**: Next.js 14+
- **UI Library**: React 18+
- **Styling**: Tailwind CSS

### Infrastructure
- **Container Orchestration**: Kubernetes
- **Local Development**: Minikube
- **Cloud Providers**: Azure (AKS) or Google Cloud (GKE) or Oracle Cloud (OKE)
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana (optional)

### Kafka Topics
| Topic | Producer | Consumer | Purpose |
|-------|----------|----------|---------|
| `task-events` | Chat API | Recurring Task Service, Audit Service | All CRUD operations |
| `reminders` | Chat API | Notification Service | Scheduled reminders |
| `task-updates` | Chat API | WebSocket Service | Real-time sync |

### Dapr Components
| Component | Type | Purpose |
|-----------|------|---------|
| `kafka-pubsub` | `pubsub.kafka` | Event streaming |
| `statestore` | `state.postgresql` | Conversation state |
| `dapr-jobs` | Jobs API | Scheduled triggers |
| `kubernetes-secrets` | `secretstores.kubernetes` | API keys, credentials |

---

## Event Schemas

### Task Event Schema
```json
{
  "event_type": "created|updated|completed|deleted",
  "task_id": 123,
  "task_data": {
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "priority": "high",
    "tags": ["shopping"],
    "due_date": "2026-02-15T10:00:00Z",
    "recurring": "weekly"
  },
  "user_id": "user_abc123",
  "timestamp": "2026-02-09T14:30:00Z"
}
```

### Reminder Event Schema
```json
{
  "task_id": 123,
  "title": "Buy groceries",
  "due_at": "2026-02-15T10:00:00Z",
  "remind_at": "2026-02-15T09:00:00Z",
  "user_id": "user_abc123"
}
```

---

## Non-Functional Requirements

### Performance
- API response time: p95 < 200ms
- Event processing latency: p95 < 1s
- Kafka throughput: 1000 events/sec minimum

### Reliability
- Service uptime: 99.9%
- Zero data loss (Kafka retention: 7 days)
- Graceful degradation (if Kafka down, queue in memory)

### Scalability
- Horizontal scaling via Kubernetes
- Stateless services (state in Dapr State Store)
- Auto-scaling based on CPU/memory

### Cost
- Free tier usage where possible (Neon, Redpanda Serverless)
- Optimize K8s resource requests/limits
- Monitor cloud costs

---

## Development Workflow

### Feature Development
1. Update `speckit.specify` with requirements
2. Update `speckit.plan` with architecture
3. Generate `speckit.tasks` with task breakdown
4. Write tests (Red)
5. Implement code (Green)
6. Refactor
7. Create PR with spec references
8. Code review + CI/CD
9. Merge
10. Deploy to Minikube
11. Deploy to cloud

### CI/CD Pipeline
- **On PR**: Lint, test, security scan
- **On Merge to Main**: Build, deploy to staging (Minikube)
- **On Tag**: Deploy to production (cloud)

---

## Governance

### Amendment Process
- Constitution changes require team discussion
- Document reasoning in ADR
- Update version and last amended date

### Compliance
- All PRs must reference spec sections
- Code review verifies:
  - Task ID in code
  - Dapr usage (no direct clients)
  - Tests written
  - Resource limits in K8s manifests
  - Health checks present
  - No hardcoded secrets

### Conflict Resolution
- Constitution supersedes all other practices
- If spec conflict: Constitution > Specify > Plan > Tasks
- Escalate ambiguities to team lead

---

## Quality Gates

### Code Merge Criteria
- [ ] All tests pass (unit + integration)
- [ ] Code coverage ≥ 80%
- [ ] Linting passes (black, ruff, mypy)
- [ ] Security scan passes
- [ ] Spec references in PR description
- [ ] Task IDs in code comments
- [ ] Documentation updated

### Deployment Criteria (Minikube)
- [ ] All pods running
- [ ] Dapr sidecars healthy
- [ ] Kafka topics accessible
- [ ] End-to-end test passes

### Deployment Criteria (Cloud)
- [ ] Minikube deployment successful
- [ ] CI/CD pipeline green
- [ ] Infrastructure as Code (Terraform/Helm) reviewed
- [ ] Monitoring dashboards configured
- [ ] Runbook created

---

**Version**: 1.0.0  
**Ratified**: 2026-02-09  
**Last Amended**: 2026-02-09

---

**This constitution is the source of truth for all development decisions. When in doubt, refer back to these principles.**