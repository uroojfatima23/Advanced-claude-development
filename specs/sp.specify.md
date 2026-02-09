# Todo Chatbot - Phase V Specification

## Project Overview

A production-grade Todo Chatbot application with advanced features, event-driven architecture using Kafka, and deployment to Kubernetes (Minikube locally, then cloud).

---

## 1. User Journeys

### Journey 1: User Sets Up Recurring Tasks
**Actor**: End User  
**Goal**: Create a task that repeats automatically  
**Steps**:
1. User opens chatbot
2. User says "Create a weekly meeting task every Monday at 9 AM"
3. System creates the first instance
4. System automatically creates next instance when current one is completed
5. User receives confirmation with recurrence pattern

**Acceptance Criteria**:
- ✓ User can specify recurrence pattern (daily, weekly, monthly)
- ✓ System creates new task instance after completion
- ✓ User can view upcoming recurring task instances
- ✓ User can modify or cancel recurrence

---

### Journey 2: User Gets Due Date Reminders
**Actor**: End User  
**Goal**: Receive timely reminders for tasks with due dates  
**Steps**:
1. User creates task with due date: "Remind me to submit report by Friday 5 PM"
2. System schedules reminder
3. System sends notification at appropriate time (e.g., 1 hour before)
4. User acknowledges reminder and completes task

**Acceptance Criteria**:
- ✓ User can set due dates using natural language
- ✓ System sends reminders at specified times
- ✓ User receives notification via configured channel
- ✓ Reminders respect user timezone

---

### Journey 3: User Organizes Tasks with Priorities and Tags
**Actor**: End User  
**Goal**: Organize tasks effectively using metadata  
**Steps**:
1. User creates task: "High priority: Fix production bug #urgent #backend"
2. System extracts priority and tags
3. User filters: "Show me all urgent tasks"
4. System displays filtered results
5. User sorts by priority

**Acceptance Criteria**:
- ✓ Support priority levels (low, medium, high, urgent)
- ✓ Support multiple tags per task
- ✓ Filter by priority, tags, or combinations
- ✓ Sort by priority, due date, creation date

---

### Journey 4: User Searches Tasks
**Actor**: End User  
**Goal**: Find specific tasks quickly  
**Steps**:
1. User has 50+ tasks in system
2. User searches: "Find tasks about customer meeting"
3. System performs full-text search
4. System returns ranked results

**Acceptance Criteria**:
- ✓ Search across task titles and descriptions
- ✓ Results ranked by relevance
- ✓ Search works with partial matches
- ✓ Fast response time (<500ms for 1000 tasks)

---

## 2. Functional Requirements

### FR-1: Recurring Tasks
**ID**: FR-1  
**Priority**: High  
**Description**: System shall support recurring tasks with flexible patterns

**Details**:
- Recurrence patterns: daily, weekly, monthly, yearly
- Custom intervals (e.g., "every 3 days", "every 2 weeks")
- Completion of one instance triggers creation of next
- User can skip or modify individual instances
- System maintains history of all instances

---

### FR-2: Due Dates & Reminders
**ID**: FR-2  
**Priority**: High  
**Description**: System shall support due dates and automated reminders

**Details**:
- Natural language due date parsing
- Timezone-aware scheduling
- Multiple reminder times (1 hour, 1 day before, custom)
- Notification delivery via event system
- Reminder acknowledgment tracking

---

### FR-3: Task Metadata (Priorities & Tags)
**ID**: FR-3  
**Priority**: Medium  
**Description**: System shall support task organization via priorities and tags

**Details**:
- Priority levels: low, medium, high, urgent
- Tag extraction from natural language
- Multiple tags per task
- Tag autocomplete suggestions
- Bulk tag operations

---

### FR-4: Search & Filter
**ID**: FR-4  
**Priority**: Medium  
**Description**: System shall provide powerful search and filtering

**Details**:
- Full-text search across title and description
- Filter by: status, priority, tags, due date range
- Combined filters (AND/OR logic)
- Sort by: priority, due date, creation date, title
- Search result highlighting

---

### FR-5: Event-Driven Architecture
**ID**: FR-5  
**Priority**: High  
**Description**: System shall use Kafka for event streaming

**Details**:
- Events: task.created, task.updated, task.completed, task.deleted
- Event consumers: RecurringTaskService, NotificationService, AuditService
- Event schema versioning
- At-least-once delivery guarantee
- Dead letter queue for failed events

---

### FR-6: Dapr Integration
**ID**: FR-6  
**Priority**: High  
**Description**: System shall use Dapr for distributed application patterns

**Details**:
- Pub/Sub component for Kafka abstraction
- State management for conversation state
- Service invocation for inter-service communication
- Jobs API for scheduled reminders
- Secrets management for credentials

---

## 3. Non-Functional Requirements

### NFR-1: Performance
- API response time: < 200ms (p95)
- Event processing latency: < 1 second
- Support 1000 concurrent users
- Database queries: < 100ms

### NFR-2: Scalability
- Horizontal scaling of all services
- Kafka partition strategy for load distribution
- Stateless service design
- Database connection pooling

### NFR-3: Reliability
- 99.9% uptime target
- Automatic retry with exponential backoff
- Circuit breaker for external dependencies
- Graceful degradation (if Kafka down, queue locally)

### NFR-4: Security
- API authentication via JWT
- Secrets stored in Kubernetes Secrets / Dapr
- TLS for all external communication
- Rate limiting per user

### NFR-5: Observability
- Structured logging (JSON)
- Distributed tracing (Dapr integration)
- Metrics: request rate, error rate, latency
- Health check endpoints

---

## 4. Domain Model

### Entities

**Task**
```
- id: integer (primary key)
- user_id: string (indexed)
- title: string (required)
- description: text
- status: enum [pending, completed, archived]
- priority: enum [low, medium, high, urgent]
- tags: array of strings
- due_date: timestamp (nullable)
- recurrence_pattern: string (nullable, e.g., "weekly")
- recurrence_parent_id: integer (nullable, self-reference)
- created_at: timestamp
- updated_at: timestamp
- completed_at: timestamp (nullable)
```

**Reminder**
```
- id: integer (primary key)
- task_id: integer (foreign key)
- remind_at: timestamp
- status: enum [scheduled, sent, acknowledged, cancelled]
- created_at: timestamp
```

**Event**
```
- event_id: uuid (primary key)
- event_type: string
- task_id: integer
- user_id: string
- payload: json
- timestamp: timestamp
```

---

## 5. Event Schemas

### task.created
```json
{
  "event_type": "task.created",
  "event_id": "uuid",
  "timestamp": "2026-02-09T10:30:00Z",
  "user_id": "user_123",
  "task_id": 42,
  "task_data": {
    "title": "Weekly team meeting",
    "priority": "high",
    "tags": ["meeting", "recurring"],
    "recurrence_pattern": "weekly",
    "due_date": "2026-02-14T09:00:00Z"
  }
}
```

### reminder.due
```json
{
  "event_type": "reminder.due",
  "event_id": "uuid",
  "timestamp": "2026-02-14T08:00:00Z",
  "user_id": "user_123",
  "task_id": 42,
  "task_title": "Weekly team meeting",
  "due_at": "2026-02-14T09:00:00Z"
}
```

---

## 6. Kafka Topics

| Topic Name | Producer | Consumer | Purpose |
|------------|----------|----------|---------|
| task-events | Chat API | RecurringTaskService, AuditService | All task CRUD operations |
| reminders | Chat API, ReminderScheduler | NotificationService | Reminder triggers |
| task-updates | Chat API | WebSocketService | Real-time client sync |

---

## 7. Deployment Requirements

### Part A: Local (Minikube)
- Deploy all services to Minikube
- Use local Kafka (Strimzi operator)
- Dapr components: Pub/Sub, State, Jobs
- Access via port-forward or Ingress

### Part B: Cloud (Azure/GCP/Oracle)
- Deploy to managed Kubernetes
- Use Redpanda Cloud or managed Kafka
- Full Dapr integration
- CI/CD pipeline (GitHub Actions)
- Monitoring & Logging setup

---

## 8. Success Metrics

- All user journeys executable end-to-end
- < 1 second event processing latency
- 99.9% event delivery success rate
- Zero manual deployment steps (full CI/CD)
- Complete observability (logs, traces, metrics)

---

## 9. Out of Scope (Phase V)

- Multi-user collaboration on tasks
- Mobile app (web only)
- File attachments to tasks
- Calendar integration
- Email notifications (use console/webhook only)

---

## 10. Assumptions & Constraints

**Assumptions**:
- Users have modern web browsers
- Cloud provider credits available
- Basic Kubernetes knowledge

**Constraints**:
- Must use specified tech stack (FastAPI, Kafka, Dapr, K8s)
- Cannot use paid APIs beyond free tiers
- Must follow Spec-Driven Development workflow
- All code generated via Claude Code (no manual coding)

---

## 11. Dependencies

**External Services**:
- Neon DB (PostgreSQL)
- Kafka/Redpanda Cloud
- Kubernetes cluster (Minikube → Cloud)
- GitHub (source control & CI/CD)

**Internal Services**:
- Chat API (existing from Phase III/IV)
- RecurringTaskService (new)
- NotificationService (new)
- ReminderScheduler (new)
- AuditService (optional)

---

## Acceptance Criteria (Overall)

✓ All advanced features implemented and tested  
✓ Event-driven architecture with Kafka functional  
✓ Dapr integration complete (Pub/Sub, State, Jobs, Secrets)  
✓ Deployed successfully to Minikube  
✓ Deployed successfully to cloud (AKS/GKE/OKE)  
✓ CI/CD pipeline operational  
✓ Monitoring and logging configured  
✓ Demo video (< 90 seconds) shows all features  
✓ GitHub repo with complete documentation  

---

**Version**: 1.0  
**Date**: February 9, 2026  
**Status**: Draft