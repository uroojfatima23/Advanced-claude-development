# Todo Chatbot - Phase V Technical Implementation Plan

**Project**: Advanced Todo Chatbot with Event-Driven Architecture  
**Version**: 1.0  
**Date**: February 9, 2026  
**Status**: Planning Complete

---

## 1. Architecture Overview

### 1.1 System Architecture

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              KUBERNETES CLUSTER (AKS/GKE/OKE)                         │
│                                                                                       │
│  ┌─────────────────────┐   ┌─────────────────────────────────────────────────────┐  │
│  │   Frontend (Next.js)│   │              Backend Services                       │  │
│  │   + Dapr Sidecar    │   │                                                     │  │
│  │                     │   │  ┌──────────────────┐  ┌──────────────────┐        │  │
│  │  - Chat UI          │   │  │  Chat API        │  │ Recurring Task   │        │  │
│  │  - Task Management  │◀──┼─▶│  + MCP Server    │  │ Service          │        │  │
│  │  - Real-time Updates│   │  │  + Dapr Sidecar  │  │ + Dapr Sidecar   │        │  │
│  └─────────────────────┘   │  └────────┬─────────┘  └────────┬─────────┘        │  │
│                            │           │                      │                  │  │
│                            │  ┌────────▼─────────┐  ┌────────▼─────────┐        │  │
│                            │  │ Notification     │  │ Reminder         │        │  │
│                            │  │ Service          │  │ Scheduler        │        │  │
│                            │  │ + Dapr Sidecar   │  │ + Dapr Sidecar   │        │  │
│                            │  └──────────────────┘  └──────────────────┘        │  │
│                            └─────────────────────────────────────────────────────┘  │
│                                                                                      │
│  ┌──────────────────────────────────────────────────────────────────────────────┐  │
│  │                         DAPR RUNTIME (Sidecars)                               │  │
│  │                                                                               │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │  │
│  │  │ Pub/Sub     │  │ State Store │  │ Jobs API    │  │ Secrets     │        │  │
│  │  │ (Kafka)     │  │ (PostgreSQL)│  │ (Scheduler) │  │ (K8s)       │        │  │
│  │  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │  │
│  └─────────┼────────────────┼────────────────┼────────────────┼───────────────┘  │
│            │                │                │                │                   │
└────────────┼────────────────┼────────────────┼────────────────┼───────────────────┘
             │                │                │                │
             ▼                ▼                ▼                ▼
    ┌────────────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐
    │ Redpanda Cloud │  │ Neon DB  │  │  Dapr    │  │  K8s Secrets     │
    │ (Kafka Topics) │  │ (State)  │  │  Jobs    │  │  (API Keys, DB)  │
    └────────────────┘  └──────────┘  └──────────┘  └──────────────────┘
```

### 1.2 Technology Stack

**Frontend**:
- Framework: Next.js 14 (App Router)
- UI: React 18, Tailwind CSS
- Real-time: WebSocket (for future enhancement)
- Deployment: Kubernetes with Dapr

**Backend - Chat API**:
- Framework: FastAPI (Python 3.11+)
- AI: OpenAI GPT-4 via MCP
- Database ORM: SQLModel
- Async: asyncio, aiohttp
- Deployment: Kubernetes with Dapr sidecar

**Microservices**:
- RecurringTaskService: FastAPI (Python)
- NotificationService: FastAPI (Python)
- ReminderScheduler: FastAPI (Python)
- All with Dapr sidecars

**Data Layer**:
- Primary Database: PostgreSQL (Neon)
- Event Streaming: Kafka (Redpanda Cloud or Strimzi)
- State Store: PostgreSQL via Dapr

**Infrastructure**:
- Orchestration: Kubernetes (Minikube → AKS/GKE/OKE)
- Service Mesh: Dapr
- Package Manager: Helm
- CI/CD: GitHub Actions
- Monitoring: Prometheus + Grafana
- Logging: EFK Stack (Elasticsearch, Fluentd, Kibana)

---

## 2. Component Breakdown

### 2.1 Frontend Service

**Purpose**: User interface for the chatbot

**Responsibilities**:
- Render chat interface
- Display task lists with filters
- Handle user input and interactions
- Real-time updates (future: WebSocket)

**Technology**:
- Next.js 14 (React Server Components)
- Tailwind CSS for styling
- Axios for API calls
- Dapr SDK for service invocation

**APIs Consumed**:
- `POST /api/chat` - Send chat messages
- `GET /api/tasks` - List tasks with filters
- `GET /api/tasks/{id}` - Get single task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

**Dependencies**:
- Chat API (via Dapr service invocation)

**Deployment**:
- Docker container
- Kubernetes Deployment (2 replicas)
- Service (ClusterIP)
- Ingress (with TLS)

---

### 2.2 Chat API + MCP Server

**Purpose**: Core backend service handling chat interactions and task operations

**Responsibilities**:
- Process chat messages via MCP
- Execute MCP tools (create_task, list_tasks, etc.)
- Publish events to Kafka via Dapr
- Manage conversation state
- Authenticate requests
- Schedule reminders via Dapr Jobs API

**Technology**:
- FastAPI with async endpoints
- MCP Python SDK for tool implementation
- OpenAI API for LLM
- SQLModel for database ORM
- Dapr SDK for Pub/Sub, State, Jobs

**MCP Tools Implemented**:
```python
# Core CRUD
- create_task(title, description, priority?, tags?, due_date?, recurrence_pattern?)
- list_tasks(filters?, sort?, limit?, offset?)
- update_task(task_id, updates)
- delete_task(task_id)
- complete_task(task_id)

# Search & Filter
- search_tasks(query)
- filter_tasks(status?, priority?, tags?, due_date_range?)

# Metadata
- get_task_stats()
- get_tags()
```

**Event Publishing**:
```python
# After task operations, publish events via Dapr
await dapr_client.publish_event(
    pubsub_name="kafka-pubsub",
    topic_name="task-events",
    data=event_data
)
```

**State Management**:
- Conversation history stored via Dapr State Store
- Session management per user

**Database Schema**:
```sql
-- Tasks table
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'pending',
    priority VARCHAR(50) DEFAULT 'medium',
    tags JSONB DEFAULT '[]',
    due_date TIMESTAMP,
    recurrence_pattern VARCHAR(100),
    recurrence_parent_id INTEGER REFERENCES tasks(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_tags ON tasks USING GIN(tags);

-- Full-text search index
CREATE INDEX idx_tasks_search ON tasks USING GIN(
    to_tsvector('english', title || ' ' || COALESCE(description, ''))
);

-- Reminders table
CREATE TABLE reminders (
    id SERIAL PRIMARY KEY,
    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
    remind_at TIMESTAMP NOT NULL,
    status VARCHAR(50) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT NOW(),
    sent_at TIMESTAMP
);

CREATE INDEX idx_reminders_task_id ON reminders(task_id);
CREATE INDEX idx_reminders_remind_at ON reminders(remind_at);
CREATE INDEX idx_reminders_status ON reminders(status);
```

**Dependencies**:
- Neon DB (PostgreSQL)
- OpenAI API
- Dapr (Pub/Sub, State, Jobs, Secrets)

**Deployment**:
- Docker container
- Kubernetes Deployment (3 replicas for HA)
- Service (ClusterIP)
- HorizontalPodAutoscaler (CPU > 70%)

---

### 2.3 RecurringTaskService

**Purpose**: Handle recurring task logic

**Responsibilities**:
- Listen to `task-events` topic
- When recurring task completed, create next instance
- Parse recurrence patterns (daily, weekly, monthly, custom)
- Calculate next occurrence date
- Maintain parent-child task relationships

**Technology**:
- FastAPI with Dapr Pub/Sub subscription
- Python dateutil for date calculations
- Dapr SDK for Pub/Sub and database access

**Event Subscription**:
```python
@app.post('/dapr/subscribe')
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/events/task-completed"
    }]

@app.post('/events/task-completed')
async def handle_task_completed(event: CloudEvent):
    task_data = event.data
    if task_data.get('recurrence_pattern'):
        await create_next_instance(task_data)
```

**Recurrence Logic**:
```python
def calculate_next_occurrence(pattern: str, current_date: datetime) -> datetime:
    """
    Patterns supported:
    - "daily" → next day
    - "weekly" → same day next week
    - "monthly" → same date next month
    - "every N days" → add N days
    - "every N weeks" → add N weeks
    """
    # Implementation with dateutil.rrule
```

**Dependencies**:
- Chat API (for creating new tasks)
- Dapr Pub/Sub
- Neon DB

**Deployment**:
- Docker container
- Kubernetes Deployment (2 replicas)
- Dapr sidecar with Pub/Sub subscription

---

### 2.4 ReminderScheduler Service

**Purpose**: Schedule and trigger reminders for tasks with due dates

**Responsibilities**:
- Listen to `task-events` for tasks with due dates
- Schedule reminders using Dapr Jobs API
- Handle reminder callbacks at scheduled times
- Publish `reminder.due` events to Kafka

**Technology**:
- FastAPI
- Dapr Jobs API for scheduling
- Dapr Pub/Sub for event publishing

**Scheduling Flow**:
```python
# 1. Listen for new tasks with due_date
@app.post('/events/task-created')
async def handle_task_created(event: CloudEvent):
    task = event.data
    if task.get('due_date'):
        await schedule_reminder(task)

# 2. Schedule reminder using Dapr Jobs API
async def schedule_reminder(task):
    remind_at = task['due_date'] - timedelta(hours=1)  # 1 hour before
    
    job_data = {
        "dueTime": remind_at.isoformat(),
        "data": {
            "task_id": task['id'],
            "task_title": task['title'],
            "user_id": task['user_id'],
            "due_at": task['due_date']
        }
    }
    
    await dapr_client.create_job(
        job_name=f"reminder-task-{task['id']}",
        job=job_data
    )

# 3. Handle callback when reminder time arrives
@app.post('/jobs/reminder-callback')
async def reminder_callback(request: Request):
    job_data = await request.json()
    
    # Publish reminder event
    await dapr_client.publish_event(
        pubsub_name="kafka-pubsub",
        topic_name="reminders",
        data={
            "event_type": "reminder.due",
            "task_id": job_data['task_id'],
            "task_title": job_data['task_title'],
            "user_id": job_data['user_id'],
            "due_at": job_data['due_at']
        }
    )
    
    return {"status": "SUCCESS"}
```

**Dependencies**:
- Dapr Jobs API
- Dapr Pub/Sub
- Neon DB (to update reminder status)

**Deployment**:
- Docker container
- Kubernetes Deployment (2 replicas)
- Dapr sidecar

---

### 2.5 NotificationService

**Purpose**: Send notifications when reminders are due

**Responsibilities**:
- Subscribe to `reminders` topic
- Process reminder events
- Send notifications (console log for Phase V, extensible to email/webhook)
- Update reminder status

**Technology**:
- FastAPI
- Dapr Pub/Sub subscription

**Event Processing**:
```python
@app.post('/dapr/subscribe')
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "reminders",
        "route": "/notifications/reminder"
    }]

@app.post('/notifications/reminder')
async def handle_reminder(event: CloudEvent):
    reminder = event.data
    
    # Log notification (Phase V)
    logger.info(f"🔔 REMINDER: {reminder['task_title']} is due at {reminder['due_at']}")
    
    # Update reminder status in database
    await update_reminder_status(reminder['task_id'], 'sent')
    
    # Future: Send email, push notification, webhook
```

**Dependencies**:
- Dapr Pub/Sub
- Neon DB

**Deployment**:
- Docker container
- Kubernetes Deployment (2 replicas)
- Dapr sidecar

---

## 3. Dapr Component Configuration

### 3.1 Pub/Sub Component (Kafka)

**File**: `dapr/components/pubsub.yaml`

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
  namespace: todo-app
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    # Local Minikube
    - name: brokers
      value: "taskflow-kafka-bootstrap.kafka.svc.cluster.local:9092"
    - name: consumerGroup
      value: "todo-service-group"
    
    # Cloud (Redpanda Cloud) - use secrets
    # - name: brokers
    #   secretKeyRef:
    #     name: kafka-secret
    #     key: bootstrap-servers
    # - name: authType
    #   value: "password"
    # - name: saslUsername
    #   secretKeyRef:
    #     name: kafka-secret
    #     key: username
    # - name: saslPassword
    #   secretKeyRef:
    #     name: kafka-secret
    #     key: password
```

**Topics**:
- `task-events`: All task CRUD operations
- `reminders`: Reminder notifications
- `task-updates`: Real-time sync (future)

---

### 3.2 State Store Component (PostgreSQL)

**File**: `dapr/components/statestore.yaml`

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
  namespace: todo-app
spec:
  type: state.postgresql
  version: v1
  metadata:
    - name: connectionString
      secretKeyRef:
        name: db-secret
        key: connection-string
    - name: tableName
      value: "dapr_state"
    - name: metadataTableName
      value: "dapr_metadata"
```

**Use Cases**:
- Conversation history storage
- Session state
- Temporary caching

---

### 3.3 Secrets Component (Kubernetes)

**File**: `dapr/components/secrets.yaml`

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
  namespace: todo-app
spec:
  type: secretstores.kubernetes
  version: v1
  metadata: []
```

**Secrets Stored**:
- `openai-api-key`
- `db-connection-string`
- `kafka-credentials` (cloud)

---

## 4. Kafka Event Architecture

### 4.1 Event Schemas

**TaskEvent**:
```json
{
  "event_type": "task.created | task.updated | task.completed | task.deleted",
  "event_id": "uuid",
  "timestamp": "ISO8601",
  "user_id": "string",
  "task_id": "integer",
  "task_data": {
    "title": "string",
    "description": "string",
    "status": "pending | completed | archived",
    "priority": "low | medium | high | urgent",
    "tags": ["array", "of", "strings"],
    "due_date": "ISO8601 | null",
    "recurrence_pattern": "string | null",
    "recurrence_parent_id": "integer | null"
  }
}
```

**ReminderEvent**:
```json
{
  "event_type": "reminder.due",
  "event_id": "uuid",
  "timestamp": "ISO8601",
  "user_id": "string",
  "task_id": "integer",
  "task_title": "string",
  "due_at": "ISO8601"
}
```

### 4.2 Event Flow

```
User Action (Chat)
       ↓
Chat API (MCP Tool)
       ↓
Database Write (Task Created/Updated)
       ↓
Publish Event to Kafka (via Dapr)
       ↓
    ┌──────────────────┬──────────────────┐
    ↓                  ↓                  ↓
Recurring Task    Reminder          Audit Service
  Service         Scheduler          (Optional)
    ↓                  ↓
Create Next       Schedule Job
 Instance         (Dapr Jobs)
                       ↓
                  Job Callback
                       ↓
                  Publish to
                  'reminders'
                       ↓
                 Notification
                   Service
```

---

## 5. API Design

### 5.1 Chat API Endpoints

**POST /api/chat**
```json
Request:
{
  "message": "Create a high priority task to review code #urgent",
  "conversation_id": "uuid",
  "user_id": "string"
}

Response:
{
  "response": "I've created a high priority task: 'Review code' with the tag #urgent.",
  "task": {
    "id": 1,
    "title": "Review code",
    "priority": "high",
    "tags": ["urgent"]
  },
  "conversation_id": "uuid"
}
```

**GET /api/tasks**
```json
Query Params:
- status: pending | completed | archived
- priority: low | medium | high | urgent
- tags: comma-separated
- due_before: ISO8601
- due_after: ISO8601
- search: string
- sort: created_at | due_date | priority
- limit: integer (default 20)
- offset: integer (default 0)

Response:
{
  "tasks": [
    {
      "id": 1,
      "title": "Review code",
      "description": null,
      "status": "pending",
      "priority": "high",
      "tags": ["urgent"],
      "due_date": "2026-02-15T10:00:00Z",
      "recurrence_pattern": null,
      "created_at": "2026-02-09T10:00:00Z",
      "updated_at": "2026-02-09T10:00:00Z"
    }
  ],
  "total": 1,
  "limit": 20,
  "offset": 0
}
```

**GET /api/tasks/{id}**
```json
Response:
{
  "id": 1,
  "title": "Review code",
  "description": "Review PR #123",
  "status": "pending",
  "priority": "high",
  "tags": ["urgent", "code-review"],
  "due_date": "2026-02-15T10:00:00Z",
  "recurrence_pattern": null,
  "created_at": "2026-02-09T10:00:00Z",
  "updated_at": "2026-02-09T10:00:00Z"
}
```

**PUT /api/tasks/{id}**
```json
Request:
{
  "title": "Review code for PR #123",
  "priority": "urgent",
  "tags": ["urgent", "code-review", "backend"]
}

Response:
{
  "id": 1,
  "title": "Review code for PR #123",
  "priority": "urgent",
  "tags": ["urgent", "code-review", "backend"],
  ...
}
```

**DELETE /api/tasks/{id}**
```json
Response:
{
  "message": "Task deleted successfully",
  "task_id": 1
}
```

**POST /api/tasks/{id}/complete**
```json
Response:
{
  "id": 1,
  "status": "completed",
  "completed_at": "2026-02-09T15:30:00Z",
  "next_instance": {  // if recurring
    "id": 2,
    "title": "Weekly team meeting",
    "due_date": "2026-02-17T09:00:00Z"
  }
}
```

### 5.2 Health & Monitoring Endpoints

**GET /health**
```json
Response:
{
  "status": "healthy",
  "timestamp": "ISO8601",
  "checks": {
    "database": "ok",
    "kafka": "ok",
    "dapr": "ok"
  }
}
```

**GET /metrics**
- Prometheus format metrics

---

## 6. Deployment Architecture

### 6.1 Local Deployment (Minikube)

**Prerequisites**:
- Minikube installed and running
- kubectl configured
- Dapr CLI installed
- Docker Desktop

**Deployment Steps**:

1. **Start Minikube**
```bash
minikube start --cpus=4 --memory=8192
minikube addons enable ingress
```

2. **Create Namespaces**
```bash
kubectl create namespace todo-app
kubectl create namespace kafka
kubectl create namespace dapr-system
```

3. **Deploy Kafka (Strimzi)**
```bash
kubectl create -f 'https://strimzi.io/install/latest?namespace=kafka'
kubectl apply -f kubernetes/minikube/kafka/kafka-cluster.yaml
kubectl apply -f kubernetes/minikube/kafka/topics.yaml
```

4. **Install Dapr**
```bash
dapr init -k --namespace dapr-system
```

5. **Deploy Dapr Components**
```bash
kubectl apply -f dapr/components/local/
```

6. **Deploy Application**
```bash
kubectl apply -f kubernetes/minikube/secrets/
kubectl apply -f kubernetes/minikube/backend/
kubectl apply -f kubernetes/minikube/recurring-task-service/
kubectl apply -f kubernetes/minikube/reminder-scheduler/
kubectl apply -f kubernetes/minikube/notification-service/
kubectl apply -f kubernetes/minikube/frontend/
kubectl apply -f kubernetes/minikube/ingress/
```

7. **Access Application**
```bash
minikube service frontend-service -n todo-app --url
```

### 6.2 Cloud Deployment (AKS/GKE/OKE)

**Prerequisites**:
- Cloud account (Azure/GCP/Oracle)
- kubectl configured for cloud cluster
- Helm installed
- Redpanda Cloud account (or Confluent Cloud)

**Deployment Steps**:

1. **Create Kubernetes Cluster**

**Azure (AKS)**:
```bash
az aks create \
  --resource-group todo-rg \
  --name todo-cluster \
  --node-count 3 \
  --node-vm-size Standard_D2s_v3 \
  --enable-cluster-autoscaler \
  --min-count 2 \
  --max-count 5

az aks get-credentials --resource-group todo-rg --name todo-cluster
```

**Google Cloud (GKE)**:
```bash
gcloud container clusters create todo-cluster \
  --zone us-central1-a \
  --num-nodes 3 \
  --machine-type e2-standard-2 \
  --enable-autoscaling \
  --min-nodes 2 \
  --max-nodes 5

gcloud container clusters get-credentials todo-cluster --zone us-central1-a
```

**Oracle Cloud (OKE)** ⭐ Recommended:
```bash
# Use OCI Console to create OKE cluster (Always Free tier)
# Download kubeconfig
export KUBECONFIG=~/kubeconfig
```

2. **Setup Redpanda Cloud**
- Create Serverless cluster
- Create topics: task-events, reminders, task-updates
- Save credentials to Kubernetes secret

3. **Install Dapr**
```bash
dapr init -k --enable-ha=true --enable-mtls=true
```

4. **Deploy with Helm**
```bash
helm install todo-chatbot ./helm/todo-chatbot \
  --namespace todo-app \
  --create-namespace \
  --values helm/todo-chatbot/values-production.yaml
```

5. **Setup Monitoring**
```bash
kubectl apply -f kubernetes/cloud/monitoring/prometheus.yaml
kubectl apply -f kubernetes/cloud/monitoring/grafana.yaml
```

6. **Configure Ingress with TLS**
```bash
kubectl apply -f kubernetes/cloud/ingress/cert-manager.yaml
kubectl apply -f kubernetes/cloud/ingress/ingress-tls.yaml
```

---

## 7. CI/CD Pipeline

### 7.1 GitHub Actions Workflow

**File**: `.github/workflows/ci-cd.yml`

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      
      - name: Run tests
        run: pytest --cov=src --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Docker images
        run: |
          docker build -t ${{ secrets.REGISTRY }}/chat-api:${{ github.sha }} ./backend
          docker build -t ${{ secrets.REGISTRY }}/recurring-task-service:${{ github.sha }} ./services/recurring-task
          docker build -t ${{ secrets.REGISTRY }}/reminder-scheduler:${{ github.sha }} ./services/reminder-scheduler
          docker build -t ${{ secrets.REGISTRY }}/notification-service:${{ github.sha }} ./services/notification
          docker build -t ${{ secrets.REGISTRY }}/frontend:${{ github.sha }} ./frontend
      
      - name: Push images
        run: |
          echo ${{ secrets.REGISTRY_PASSWORD }} | docker login -u ${{ secrets.REGISTRY_USER }} --password-stdin
          docker push ${{ secrets.REGISTRY }}/chat-api:${{ github.sha }}
          docker push ${{ secrets.REGISTRY }}/recurring-task-service:${{ github.sha }}
          docker push ${{ secrets.REGISTRY }}/reminder-scheduler:${{ github.sha }}
          docker push ${{ secrets.REGISTRY }}/notification-service:${{ github.sha }}
          docker push ${{ secrets.REGISTRY }}/frontend:${{ github.sha }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup kubectl
        uses: azure/setup-kubectl@v3
      
      - name: Configure kubeconfig
        run: |
          echo "${{ secrets.KUBECONFIG }}" | base64 -d > kubeconfig
          export KUBECONFIG=kubeconfig
      
      - name: Deploy with Helm
        run: |
          helm upgrade --install todo-chatbot ./helm/todo-chatbot \
            --namespace todo-app \
            --set image.tag=${{ github.sha }} \
            --values helm/todo-chatbot/values-production.yaml
      
      - name: Run smoke tests
        run: ./scripts/smoke-test.sh
```

---

## 8. Security Design

### 8.1 Authentication & Authorization

**Approach**: JWT-based authentication

**Flow**:
1. User authenticates (external auth provider)
2. Receives JWT token
3. Token included in all API requests
4. Backend validates JWT on each request
5. User ID extracted from JWT claims

**Implementation**:
```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    # Validate JWT
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload['user_id']
    except:
        raise HTTPException(status_code=401, detail="Invalid token")
```

### 8.2 Secrets Management

**Kubernetes Secrets**:
- Database credentials
- API keys (OpenAI)
- Kafka credentials
- JWT secret

**Access via Dapr**:
```python
secret = await dapr_client.get_secret(
    store_name="kubernetes-secrets",
    key="openai-api-key"
)
```

### 8.3 Network Security

- All inter-service communication via Dapr (mTLS enabled)
- Ingress with TLS certificates (Let's Encrypt)
- Network policies to restrict pod-to-pod communication
- API rate limiting per user

---

## 9. Testing Strategy

### 9.1 Unit Tests

**Coverage Target**: > 80%

**Framework**: pytest

**Areas**:
- MCP tool functions
- Event schema validation
- Recurrence pattern parsing
- Date calculations
- Business logic functions

**Example**:
```python
def test_create_task_with_recurrence():
    task = create_task(
        title="Weekly meeting",
        recurrence_pattern="weekly"
    )
    assert task.recurrence_pattern == "weekly"
    assert task.status == "pending"
```

### 9.2 Integration Tests

**Framework**: pytest + testcontainers

**Setup**:
- Spin up PostgreSQL container
- Spin up Kafka container
- Run tests against real services

**Areas**:
- API endpoints
- Database operations
- Kafka event publishing/consuming
- Dapr component integration

**Example**:
```python
@pytest.mark.integration
async def test_task_created_event_published():
    # Create task via API
    response = await client.post("/api/tasks", json={
        "title": "Test task"
    })
    
    # Verify event published to Kafka
    consumer = KafkaConsumer('task-events')
    messages = consumer.poll(timeout_ms=5000)
    assert len(messages) > 0
    assert messages[0]['event_type'] == 'task.created'
```

### 9.3 End-to-End Tests

**Framework**: Playwright (for frontend) + pytest (for API)

**Scenarios**:
- Complete user journey: create recurring task → complete → verify next instance
- Create task with due date → verify reminder scheduled
- Search and filter tasks
- Tag extraction and filtering

**Example**:
```python
@pytest.mark.e2e
async def test_recurring_task_flow():
    # Create recurring task
    task = await create_task(title="Daily standup", recurrence="daily")
    
    # Complete task
    await complete_task(task.id)
    
    # Wait and verify next instance created
    await asyncio.sleep(2)
    tasks = await list_tasks()
    next_instance = [t for t in tasks if t.recurrence_parent_id == task.id]
    assert len(next_instance) == 1
```

---

## 10. Monitoring & Observability

### 10.1 Metrics (Prometheus)

**Metrics to Track**:
- Request rate (requests/second)
- Error rate (errors/total requests)
- Request latency (p50, p95, p99)
- Event processing lag (Kafka consumer lag)
- Task creation rate
- Reminder success rate
- Database connection pool usage

**Implementation**:
```python
from prometheus_client import Counter, Histogram

task_created_counter = Counter('tasks_created_total', 'Total tasks created')
request_latency = Histogram('http_request_duration_seconds', 'Request latency')

@request_latency.time()
async def create_task_endpoint(...):
    task = await create_task(...)
    task_created_counter.inc()
    return task
```

### 10.2 Logging (Structured JSON)

**Format**: JSON with standard fields

**Example**:
```json
{
  "timestamp": "2026-02-09T10:30:00Z",
  "level": "INFO",
  "service": "chat-api",
  "trace_id": "uuid",
  "user_id": "user_123",
  "message": "Task created successfully",
  "task_id": 42,
  "duration_ms": 45
}
```

**Implementation**:
```python
import structlog

logger = structlog.get_logger()
logger.info("task.created", task_id=task.id, user_id=user_id)
```

### 10.3 Distributed Tracing

**Tool**: Dapr-integrated tracing (Zipkin/Jaeger)

**Automatic**: Dapr sidecars automatically trace requests across services

**View**: Grafana dashboards showing trace spans

---

## 11. Performance Considerations

### 11.1 Database Optimization

- **Indexes**: On user_id, status, due_date, tags (GIN)
- **Connection Pooling**: SQLAlchemy pool size = 20
- **Query Optimization**: Use SELECT only needed fields
- **Pagination**: Always use LIMIT/OFFSET

### 11.2 Caching Strategy

- **Conversation State**: Cache in Dapr State Store
- **Task Lists**: Cache frequently accessed lists (Redis future enhancement)
- **Tag Autocomplete**: Cache popular tags

### 11.3 Async Processing

- All I/O operations use async/await
- Event publishing is non-blocking
- Background tasks for heavy operations

### 11.4 Scalability

- **Horizontal**: All services stateless, can scale via HPA
- **Kafka Partitions**: 3 partitions per topic for parallel processing
- **Database**: Neon auto-scaling
- **Load Balancing**: Kubernetes Service load balances across replicas

---

## 12. Implementation Sequence

### Phase 1: Foundation (Week 1)
1. Setup Minikube environment
2. Deploy Kafka (Strimzi)
3. Install Dapr
4. Setup Dapr components (Pub/Sub, State, Secrets)
5. Database schema migrations

### Phase 2: Core Features (Week 2)
1. Event schemas and publisher
2. Update MCP tools for priorities, tags, due dates
3. Search and filter functionality
4. RecurringTaskService implementation
5. Unit tests

### Phase 3: Advanced Features (Week 3)
1. ReminderScheduler with Dapr Jobs
2. NotificationService
3. Integration tests
4. Minikube deployment and testing

### Phase 4: Cloud Deployment (Week 4)
1. Setup cloud Kubernetes cluster
2. Setup Redpanda Cloud
3. Update Dapr components for cloud
4. Deploy application with Helm
5. Setup monitoring and logging
6. CI/CD pipeline
7. E2E testing on cloud

### Phase 5: Documentation & Submission
1. Complete README
2. Create demo video
3. Final testing
4. Submit project

---

## 13. Risk Mitigation

### 13.1 Technical Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Kafka unavailable | High | Graceful degradation: queue events locally, retry |
| Database connection loss | High | Connection pool with retries, circuit breaker |
| Dapr sidecar failure | Medium | Health checks, automatic restart, fallback to direct calls |
| Clock drift for reminders | Medium | Use UTC everywhere, server-side scheduling |
| Event ordering issues | Medium | Use Kafka partition keys (user_id) |

### 13.2 Operational Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Cloud costs exceed budget | Medium | Use free tiers, set budget alerts, auto-scaling limits |
| Deployment failures | High | Blue-green deployment, rollback strategy, smoke tests |
| Data loss | High | Database backups, Kafka retention policy |
| Security breach | High | JWT validation, secrets management, network policies |

---

## 14. Success Criteria

✅ All user journeys working end-to-end  
✅ Event-driven architecture with Kafka operational  
✅ Dapr integration complete (Pub/Sub, State, Jobs, Secrets)  
✅ Recurring tasks automatically create next instance  
✅ Reminders triggered at scheduled times  
✅ Search, filter, sort functionality working  
✅ Deployed successfully to Minikube  
✅ Deployed successfully to cloud (AKS/GKE/OKE)  
✅ CI/CD pipeline operational  
✅ Monitoring dashboards showing metrics  
✅ Test coverage > 80%  
✅ API response time < 200ms (p95)  
✅ Event processing latency < 1 second  
✅ Zero hardcoded secrets in code  

---

**Version**: 1.0  
**Status**: Ready for Implementation  
**Next Step**: Begin Task T-A1.1 (Install and Configure Kafka Locally)