# Phase V - Implementation Tasks

**Project**: Todo Chatbot Advanced Features + Cloud Deployment  
**Status**: Planning  
**Last Updated**: February 9, 2026

---

## Task Categories

- **Part A**: Advanced Features Implementation
- **Part B**: Local Deployment (Minikube)
- **Part C**: Cloud Deployment
- **Part D**: Observability & Documentation

---

# PART A: ADVANCED FEATURES

## A1: Setup Event-Driven Architecture

### Task A1.1: Install and Configure Kafka Locally
**ID**: T-A1.1  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: None  
**References**: constitution.md, sp.specify.md §FR-5

**Description**: Set up Kafka using Docker Compose for local development

**Steps**:
1. Create `docker-compose.yml` with Kafka and Zookeeper
2. Configure Kafka broker settings
3. Create required topics: `task-events`, `reminders`, `task-updates`
4. Test connectivity with Python client
5. Document connection strings

**Acceptance Criteria**:
- ✓ Kafka running on localhost:9092
- ✓ All three topics created
- ✓ Can publish and consume test messages
- ✓ Connection settings in `.env` file

**Files to Create/Modify**:
- `docker-compose.yml`
- `.env.example`
- `scripts/setup-kafka.sh`

---

### Task A1.2: Define Event Schemas
**ID**: T-A1.2  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: None  
**References**: sp.specify.md §5 (Event Schemas)

**Description**: Create Pydantic models for all event types

**Steps**:
1. Create `src/backend/events/schemas.py`
2. Define `TaskCreatedEvent` model
3. Define `TaskUpdatedEvent` model
4. Define `TaskCompletedEvent` model
5. Define `ReminderDueEvent` model
6. Add validation and serialization

**Acceptance Criteria**:
- ✓ All event types have Pydantic models
- ✓ JSON serialization/deserialization works
- ✓ Schema validation catches invalid events
- ✓ Unit tests for each schema

**Files to Create/Modify**:
- `src/backend/events/schemas.py`
- `tests/test_event_schemas.py`

---

### Task A1.3: Create Event Publisher Service
**ID**: T-A1.3  
**Priority**: High  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-A1.1, T-A1.2  
**References**: sp.plan.md §3.2 (Event Publishing)

**Description**: Build service to publish events to Kafka topics

**Steps**:
1. Create `src/backend/events/publisher.py`
2. Implement `KafkaPublisher` class with async support
3. Add methods: `publish_task_created`, `publish_task_updated`, etc.
4. Implement retry logic with exponential backoff
5. Add error handling and logging
6. Create dead letter queue for failed publishes

**Acceptance Criteria**:
- ✓ Can publish events to all topics
- ✓ Retries on transient failures (3 attempts)
- ✓ Logs all publish attempts
- ✓ Failed events go to DLQ
- ✓ Integration tests pass

**Files to Create/Modify**:
- `src/backend/events/publisher.py`
- `src/backend/config.py` (add Kafka settings)
- `tests/integration/test_kafka_publisher.py`

---

## A2: Implement Recurring Tasks

### Task A2.1: Update Database Schema for Recurrence
**ID**: T-A2.1  
**Priority**: High  
**Estimated Time**: 45 minutes  
**Prerequisites**: None  
**References**: sp.specify.md §4 (Domain Model)

**Description**: Add recurrence fields to Task model

**Steps**:
1. Create Alembic migration for new fields
2. Add `recurrence_pattern` column (nullable string)
3. Add `recurrence_parent_id` column (self-referencing FK)
4. Add `recurrence_config` JSONB column for advanced patterns
5. Update SQLModel Task class
6. Run migration on dev database

**Acceptance Criteria**:
- ✓ Migration runs without errors
- ✓ New columns exist in database
- ✓ Task model updated with new fields
- ✓ Backward compatible (existing tasks unaffected)

**Files to Create/Modify**:
- `alembic/versions/xxx_add_recurrence_fields.py`
- `src/backend/models/task.py`
- `tests/test_task_model.py`

---

### Task A2.2: Create RecurringTaskService
**ID**: T-A2.2  
**Priority**: High  
**Estimated Time**: 2 hours  
**Prerequisites**: T-A2.1, T-A1.3  
**References**: sp.plan.md §4.3 (Recurring Task Service)

**Description**: Build service to handle recurring task logic

**Steps**:
1. Create `src/backend/services/recurring_task_service.py`
2. Implement `RecurringTaskService` class
3. Add method `create_next_instance(task_id)` 
4. Parse recurrence patterns (daily, weekly, monthly, custom)
5. Calculate next occurrence date
6. Create new task instance with parent reference
7. Listen to `task-events` topic for completions
8. When recurring task completed, create next instance

**Acceptance Criteria**:
- ✓ Supports daily, weekly, monthly patterns
- ✓ Creates next instance when current completes
- ✓ Maintains parent-child relationship
- ✓ Handles timezone correctly
- ✓ Integration tests with Kafka

**Files to Create/Modify**:
- `src/backend/services/recurring_task_service.py`
- `src/backend/utils/recurrence.py` (pattern parser)
- `tests/test_recurring_task_service.py`

---

### Task A2.3: Add Recurrence to MCP Tools
**ID**: T-A2.3  
**Priority**: Medium  
**Estimated Time**: 1 hour  
**Prerequisites**: T-A2.2  
**References**: sp.plan.md §3.1 (MCP Interface)

**Description**: Update MCP tools to support creating recurring tasks

**Steps**:
1. Update `create_task` tool to accept `recurrence_pattern` parameter
2. Add natural language parsing: "every Monday", "daily", "weekly"
3. Extract and validate recurrence pattern
4. Store in database
5. Publish `task.created` event with recurrence info
6. Update tool documentation

**Acceptance Criteria**:
- ✓ User can say "Create recurring task every Monday"
- ✓ Pattern extracted and stored correctly
- ✓ Event published with recurrence data
- ✓ First instance created immediately
- ✓ Chatbot confirms recurrence pattern

**Files to Create/Modify**:
- `src/backend/mcp/tools/task_tools.py`
- `src/backend/mcp/prompts.py` (update system prompt)
- `tests/test_mcp_recurring_tasks.py`

---

## A3: Implement Due Dates & Reminders

### Task A3.1: Update Database Schema for Reminders
**ID**: T-A3.1  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: None  
**References**: sp.specify.md §4 (Domain Model - Reminder)

**Description**: Create Reminder table

**Steps**:
1. Create Alembic migration for Reminder table
2. Define columns: id, task_id, remind_at, status, created_at
3. Add foreign key constraint to Task
4. Create index on `remind_at` for efficient queries
5. Update SQLModel Reminder class
6. Run migration

**Acceptance Criteria**:
- ✓ Reminder table created
- ✓ FK relationship to Task established
- ✓ Index on remind_at exists
- ✓ Can create/query reminders

**Files to Create/Modify**:
- `alembic/versions/xxx_create_reminder_table.py`
- `src/backend/models/reminder.py`
- `tests/test_reminder_model.py`

---

### Task A3.2: Build ReminderScheduler Service
**ID**: T-A3.2  
**Priority**: High  
**Estimated Time**: 2 hours  
**Prerequisites**: T-A3.1, T-A1.3  
**References**: sp.plan.md §4.4 (Reminder Scheduler)

**Description**: Service to schedule and trigger reminders

**Steps**:
1. Create `src/backend/services/reminder_scheduler.py`
2. When task with due_date created, calculate reminder times
3. Create Reminder records in database
4. Use Dapr Jobs API to schedule exact-time callbacks
5. When callback fires, publish `reminder.due` event to Kafka
6. Update reminder status to 'sent'
7. Handle cancellation (if task completed early)

**Acceptance Criteria**:
- ✓ Reminders scheduled when task created
- ✓ Dapr Jobs API used for scheduling
- ✓ Callback fires at correct time
- ✓ Event published to `reminders` topic
- ✓ Handles timezone correctly

**Files to Create/Modify**:
- `src/backend/services/reminder_scheduler.py`
- `src/backend/api/routes/jobs.py` (Dapr callback endpoint)
- `tests/test_reminder_scheduler.py`

---

### Task A3.3: Build NotificationService Consumer
**ID**: T-A3.3  
**Priority**: Medium  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-A3.2  
**References**: sp.plan.md §4.5 (Notification Service)

**Description**: Service to consume reminder events and send notifications

**Steps**:
1. Create `src/backend/services/notification_service.py`
2. Subscribe to `reminders` topic via Dapr Pub/Sub
3. When `reminder.due` event received, send notification
4. For Phase V: log to console (webhook optional)
5. Include task title, due time in notification
6. Mark reminder as acknowledged

**Acceptance Criteria**:
- ✓ Subscribes to reminders topic
- ✓ Processes events reliably
- ✓ Logs notification to console
- ✓ Updates reminder status
- ✓ Handles errors gracefully

**Files to Create/Modify**:
- `src/backend/services/notification_service.py`
- `src/backend/api/routes/subscriptions.py` (Dapr subscription endpoint)
- `tests/test_notification_service.py`

---

### Task A3.4: Add Due Date Parsing to MCP
**ID**: T-A3.4  
**Priority**: Medium  
**Estimated Time**: 1 hour  
**Prerequisites**: T-A3.2  
**References**: sp.specify.md §FR-2

**Description**: Enable natural language due date parsing in chatbot

**Steps**:
1. Install `dateparser` library
2. Update `create_task` tool to parse due dates
3. Support: "tomorrow", "Friday 5pm", "in 3 days", "2026-02-15"
4. Extract timezone from user context
5. Store as UTC timestamp in database
6. Trigger reminder scheduling

**Acceptance Criteria**:
- ✓ Parses various date formats
- ✓ Handles relative dates ("tomorrow")
- ✓ Timezone-aware
- ✓ Creates reminder automatically
- ✓ Chatbot confirms due date

**Files to Create/Modify**:
- `src/backend/mcp/tools/task_tools.py`
- `src/backend/utils/date_parser.py`
- `tests/test_date_parsing.py`

---

## A4: Implement Priorities, Tags, Search, Filter

### Task A4.1: Add Priority and Tags to Database
**ID**: T-A4.1  
**Priority**: Medium  
**Estimated Time**: 30 minutes  
**Prerequisites**: None  
**References**: sp.specify.md §FR-3

**Description**: Update Task model with priority and tags

**Steps**:
1. Create migration to add `priority` enum column
2. Add `tags` JSONB array column
3. Create GIN index on tags for fast search
4. Update Task model
5. Run migration

**Acceptance Criteria**:
- ✓ Priority column with enum (low, medium, high, urgent)
- ✓ Tags stored as JSON array
- ✓ Index enables fast tag queries
- ✓ Default priority is 'medium'

**Files to Create/Modify**:
- `alembic/versions/xxx_add_priority_tags.py`
- `src/backend/models/task.py`

---

### Task A4.2: Implement Tag Extraction in MCP
**ID**: T-A4.2  
**Priority**: Medium  
**Estimated Time**: 1 hour  
**Prerequisites**: T-A4.1  
**References**: sp.plan.md §3.1

**Description**: Extract tags and priority from natural language

**Steps**:
1. Update `create_task` tool to parse priority keywords
2. Extract hashtags as tags (#urgent, #backend)
3. Parse priority from phrases: "high priority", "urgent", "important"
4. Store tags array in database
5. Return confirmation with extracted metadata

**Acceptance Criteria**:
- ✓ Hashtags extracted as tags
- ✓ Priority keywords detected
- ✓ Multiple tags supported
- ✓ Case-insensitive matching

**Files to Create/Modify**:
- `src/backend/mcp/tools/task_tools.py`
- `src/backend/utils/tag_extractor.py`
- `tests/test_tag_extraction.py`

---

### Task A4.3: Build Search Functionality
**ID**: T-A4.3  
**Priority**: Medium  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-A4.1  
**References**: sp.specify.md §FR-4

**Description**: Implement full-text search across tasks

**Steps**:
1. Add PostgreSQL full-text search index on title + description
2. Create `search_tasks` MCP tool
3. Implement query parsing and ranking
4. Return results ordered by relevance
5. Highlight matching terms
6. Add pagination support

**Acceptance Criteria**:
- ✓ Searches title and description
- ✓ Partial matches work
- ✓ Results ranked by relevance
- ✓ Response time < 500ms
- ✓ Handles special characters

**Files to Create/Modify**:
- `alembic/versions/xxx_add_search_index.py`
- `src/backend/mcp/tools/search_tools.py`
- `src/backend/services/search_service.py`
- `tests/test_search.py`

---

### Task A4.4: Build Filter and Sort Functionality
**ID**: T-A4.4  
**Priority**: Medium  
**Estimated Time**: 1 hour  
**Prerequisites**: T-A4.1, T-A3.1  
**References**: sp.specify.md §FR-4

**Description**: Enable filtering and sorting tasks

**Steps**:
1. Create `filter_tasks` MCP tool
2. Support filters: status, priority, tags, due_date_range
3. Support combined filters (AND logic)
4. Add sorting: priority, due_date, created_at
5. Return filtered and sorted results

**Acceptance Criteria**:
- ✓ Filter by any metadata field
- ✓ Multiple filters combine with AND
- ✓ Sort ascending/descending
- ✓ Fast query performance (<200ms)

**Files to Create/Modify**:
- `src/backend/mcp/tools/search_tools.py`
- `src/backend/services/filter_service.py`
- `tests/test_filter_sort.py`

---

# PART B: LOCAL DEPLOYMENT (MINIKUBE)

## B1: Setup Minikube Environment

### Task B1.1: Install and Configure Minikube
**ID**: T-B1.1  
**Priority**: High  
**Estimated Time**: 45 minutes  
**Prerequisites**: None  
**References**: sp.plan.md §6.1

**Description**: Set up local Kubernetes cluster

**Steps**:
1. Install Minikube
2. Start cluster with sufficient resources (4 CPU, 8GB RAM)
3. Enable ingress addon
4. Verify kubectl connectivity
5. Create namespaces: `todo-app`, `kafka`, `dapr-system`

**Acceptance Criteria**:
- ✓ Minikube running
- ✓ kubectl configured
- ✓ Namespaces created
- ✓ Can deploy test pod

**Files to Create/Modify**:
- `docs/minikube-setup.md`
- `scripts/minikube-start.sh`

---

### Task B1.2: Deploy Kafka to Minikube (Strimzi)
**ID**: T-B1.2  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-B1.1  
**References**: Document §Kafka Setup

**Description**: Deploy Kafka using Strimzi operator

**Steps**:
1. Install Strimzi operator in `kafka` namespace
2. Create `kafka-cluster.yaml` with single broker config
3. Deploy Kafka cluster
4. Create topics via KafkaTopic CRDs
5. Test connectivity from pod
6. Document bootstrap server address

**Acceptance Criteria**:
- ✓ Kafka broker running
- ✓ Topics created: task-events, reminders, task-updates
- ✓ Can produce/consume from within cluster
- ✓ Bootstrap server: `taskflow-kafka-bootstrap.kafka.svc.cluster.local:9092`

**Files to Create/Modify**:
- `kubernetes/minikube/kafka/strimzi-install.yaml`
- `kubernetes/minikube/kafka/kafka-cluster.yaml`
- `kubernetes/minikube/kafka/topics.yaml`

---

### Task B1.3: Install Dapr on Minikube
**ID**: T-B1.3  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: T-B1.1  
**References**: Document §Dapr Integration

**Description**: Install Dapr runtime on Minikube

**Steps**:
1. Install Dapr CLI
2. Run `dapr init -k` to install on Kubernetes
3. Verify Dapr components in `dapr-system` namespace
4. Test Dapr sidecar injection
5. Configure Dapr dashboard

**Acceptance Criteria**:
- ✓ Dapr control plane running
- ✓ Dapr sidecar injector works
- ✓ Dashboard accessible
- ✓ Can call Dapr APIs

**Files to Create/Modify**:
- `docs/dapr-setup.md`
- `scripts/install-dapr.sh`

---

## B2: Deploy Dapr Components

### Task B2.1: Create Dapr Pub/Sub Component
**ID**: T-B2.1  
**Priority**: High  
**Estimated Time**: 45 minutes  
**Prerequisites**: T-B1.2, T-B1.3  
**References**: Document §Dapr - Pub/Sub

**Description**: Configure Dapr Kafka Pub/Sub component

**Steps**:
1. Create `dapr/components/pubsub.yaml`
2. Configure type: `pubsub.kafka`
3. Set broker address from Kafka service
4. Add consumer group settings
5. Deploy component to cluster
6. Test publish/subscribe via Dapr API

**Acceptance Criteria**:
- ✓ Component deployed
- ✓ Can publish via Dapr HTTP API
- ✓ Can subscribe to topics
- ✓ Events flow through Kafka

**Files to Create/Modify**:
- `dapr/components/pubsub.yaml`
- `tests/integration/test_dapr_pubsub.py`

---

### Task B2.2: Create Dapr State Store Component
**ID**: T-B2.2  
**Priority**: Medium  
**Estimated Time**: 30 minutes  
**Prerequisites**: T-B1.3  
**References**: Document §Dapr - State Management

**Description**: Configure PostgreSQL state store for Dapr

**Steps**:
1. Create `dapr/components/statestore.yaml`
2. Configure type: `state.postgresql`
3. Use Neon DB connection string (from secret)
4. Set table name: `dapr_state`
5. Deploy component
6. Test save/get state

**Acceptance Criteria**:
- ✓ Component deployed
- ✓ Can save state via Dapr
- ✓ State persists in database
- ✓ Key-value operations work

**Files to Create/Modify**:
- `dapr/components/statestore.yaml`
- `kubernetes/minikube/secrets/db-secret.yaml`

---

### Task B2.3: Create Dapr Secrets Component
**ID**: T-B2.3  
**Priority**: Medium  
**Estimated Time**: 20 minutes  
**Prerequisites**: T-B1.3  
**References**: Document §Dapr - Secrets

**Description**: Configure Kubernetes secrets for Dapr

**Steps**:
1. Create `dapr/components/secrets.yaml`
2. Configure type: `secretstores.kubernetes`
3. Create K8s secrets for: DB credentials, OpenAI API key, Kafka creds
4. Deploy secrets and component
5. Test secret retrieval via Dapr

**Acceptance Criteria**:
- ✓ Secrets component deployed
- ✓ All secrets stored in K8s
- ✓ Dapr can retrieve secrets
- ✓ Secrets not in source code

**Files to Create/Modify**:
- `dapr/components/secrets.yaml`
- `kubernetes/minikube/secrets/app-secrets.yaml`
- `.env.example` (template, no actual secrets)

---

## B3: Deploy Application to Minikube

### Task B3.1: Create Backend Deployment Manifests
**ID**: T-B3.1  
**Priority**: High  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-B2.1, T-B2.2, T-B2.3  
**References**: sp.plan.md §6.2

**Description**: Create Kubernetes manifests for backend services

**Steps**:
1. Create `kubernetes/minikube/backend/deployment.yaml`
2. Define Deployment with Dapr sidecar annotations
3. Set environment variables from ConfigMap/Secrets
4. Configure resource limits
5. Add health check probes
6. Create Service for backend
7. Deploy and verify

**Acceptance Criteria**:
- ✓ Backend pod running with Dapr sidecar
- ✓ Service accessible within cluster
- ✓ Health checks passing
- ✓ Logs showing Dapr connection

**Files to Create/Modify**:
- `kubernetes/minikube/backend/deployment.yaml`
- `kubernetes/minikube/backend/service.yaml`
- `kubernetes/minikube/backend/configmap.yaml`

---

### Task B3.2: Create Microservices Deployments
**ID**: T-B3.2  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-B3.1  
**References**: sp.plan.md §4

**Description**: Deploy RecurringTaskService and NotificationService

**Steps**:
1. Create deployment manifests for each service
2. Configure Dapr sidecars
3. Set up Pub/Sub subscriptions
4. Deploy services
5. Verify event consumption

**Acceptance Criteria**:
- ✓ Both services deployed
- ✓ Subscribing to correct topics
- ✓ Processing events successfully
- ✓ Logs show event handling

**Files to Create/Modify**:
- `kubernetes/minikube/recurring-task-service/deployment.yaml`
- `kubernetes/minikube/notification-service/deployment.yaml`

---

### Task B3.3: Create Frontend Deployment
**ID**: T-B3.3  
**Priority**: Medium  
**Estimated Time**: 45 minutes  
**Prerequisites**: T-B3.1  
**References**: sp.plan.md §6.2

**Description**: Deploy frontend to Minikube

**Steps**:
1. Build frontend Docker image
2. Create deployment manifest
3. Create Service (ClusterIP)
4. Configure Ingress for external access
5. Deploy and test access via browser

**Acceptance Criteria**:
- ✓ Frontend accessible via Ingress
- ✓ Can communicate with backend
- ✓ Chatbot interface loads
- ✓ Can create and view tasks

**Files to Create/Modify**:
- `kubernetes/minikube/frontend/deployment.yaml`
- `kubernetes/minikube/frontend/service.yaml`
- `kubernetes/minikube/frontend/ingress.yaml`

---

### Task B3.4: Test Full Application on Minikube
**ID**: T-B3.4  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-B3.1, T-B3.2, T-B3.3  
**References**: sp.specify.md §1 (User Journeys)

**Description**: End-to-end testing on Minikube

**Test Cases**:
1. Create recurring task → verify next instance created
2. Create task with due date → verify reminder scheduled
3. Add tags and priority → verify filtering works
4. Search tasks → verify results
5. Check Kafka topics for events
6. Check Dapr metrics

**Acceptance Criteria**:
- ✓ All user journeys work
- ✓ Events published to Kafka
- ✓ Microservices process events
- ✓ No errors in logs
- ✓ Performance acceptable

**Files to Create/Modify**:
- `tests/e2e/test_minikube_deployment.py`
- `docs/minikube-testing.md`

---

# PART C: CLOUD DEPLOYMENT

## C1: Setup Cloud Infrastructure

### Task C1.1: Create Kubernetes Cluster (Choose One)
**ID**: T-C1.1  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: Cloud account setup  
**References**: Document §Cloud Setup

**Description**: Provision managed Kubernetes cluster

**Azure (AKS)**:
1. Create resource group
2. Create AKS cluster (2-3 nodes, Standard_D2s_v3)
3. Configure kubectl context
4. Enable cluster autoscaler
5. Create namespaces

**OR Google Cloud (GKE)**:
1. Enable GKE API
2. Create GKE cluster (e1-standard-2, 2-3 nodes)
3. Get credentials
4. Create namespaces

**OR Oracle Cloud (OKE)** ⭐ Recommended:
1. Create OKE cluster (free tier: 4 OCPU, 24GB)
2. Download kubeconfig
3. Create namespaces

**Acceptance Criteria**:
- ✓ Cluster running
- ✓ kubectl connected
- ✓ Namespaces created
- ✓ Cluster accessible

**Files to Create/Modify**:
- `terraform/main.tf` (IaC approach) OR
- `scripts/create-cluster.sh` (CLI approach)
- `docs/cloud-setup-[provider].md`

---

### Task C1.2: Setup Redpanda Cloud (or Kafka Alternative)
**ID**: T-C1.2  
**Priority**: High  
**Estimated Time**: 45 minutes  
**Prerequisites**: None  
**References**: Document §Kafka Recommendations

**Description**: Set up managed Kafka service

**Steps**:
1. Sign up for Redpanda Cloud (Serverless free tier)
2. Create cluster
3. Create topics: task-events, reminders, task-updates
4. Generate SASL credentials
5. Store credentials in K8s secret
6. Test connectivity

**Acceptance Criteria**:
- ✓ Redpanda cluster created
- ✓ Topics exist
- ✓ Credentials stored securely
- ✓ Can connect from K8s

**Files to Create/Modify**:
- `kubernetes/cloud/secrets/kafka-secret.yaml`
- `docs/redpanda-setup.md`

---

### Task C1.3: Install Dapr on Cloud Cluster
**ID**: T-C1.3  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: T-C1.1  
**References**: Document §Dapr Integration

**Description**: Install Dapr on cloud Kubernetes

**Steps**:
1. Run `dapr init -k --namespace dapr-system`
2. Verify Dapr components deployed
3. Configure high availability mode
4. Enable mTLS
5. Configure observability (Prometheus, Grafana)

**Acceptance Criteria**:
- ✓ Dapr running in HA mode
- ✓ mTLS enabled
- ✓ Dashboard accessible
- ✓ Metrics available

**Files to Create/Modify**:
- `kubernetes/cloud/dapr/config.yaml`
- `scripts/install-dapr-cloud.sh`

---

## C2: Deploy Application to Cloud

### Task C2.1: Update Dapr Components for Cloud
**ID**: T-C2.1  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-C1.2, T-C1.3  
**References**: dapr/components/

**Description**: Configure Dapr components for cloud environment

**Steps**:
1. Update `pubsub.yaml` with Redpanda Cloud credentials
2. Update `statestore.yaml` with production DB settings
3. Update `secrets.yaml` for cloud secrets manager
4. Deploy all components
5. Test connectivity

**Acceptance Criteria**:
- ✓ Pub/Sub connects to Redpanda Cloud
- ✓ State store uses production DB
- ✓ Secrets retrieved securely
- ✓ All components healthy

**Files to Create/Modify**:
- `dapr/components/cloud/pubsub.yaml`
- `dapr/components/cloud/statestore.yaml`
- `dapr/components/cloud/secrets.yaml`

---

### Task C2.2: Deploy Application Using Helm
**ID**: T-C2.2  
**Priority**: High  
**Estimated Time**: 2 hours  
**Prerequisites**: T-C2.1, Phase IV (Helm charts)  
**References**: sp.plan.md §6.3

**Description**: Deploy application using Helm charts

**Steps**:
1. Update Helm values for cloud environment
2. Set production resource limits
3. Configure horizontal pod autoscaling
4. Set up Ingress with TLS
5. Deploy using `helm upgrade --install`
6. Verify all pods running

**Acceptance Criteria**:
- ✓ All services deployed
- ✓ Ingress configured with domain
- ✓ TLS certificates working
- ✓ Application accessible publicly
- ✓ HPA configured

**Files to Create/Modify**:
- `helm/todo-chatbot/values-production.yaml`
- `kubernetes/cloud/ingress/ingress.yaml`
- `scripts/deploy-to-cloud.sh`

---

### Task C2.3: Configure Monitoring and Logging
**ID**: T-C2.3  
**Priority**: Medium  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-C2.2  
**References**: sp.specify.md §NFR-5

**Description**: Set up observability stack

**Steps**:
1. Install Prometheus for metrics
2. Install Grafana for dashboards
3. Configure Dapr metrics collection
4. Set up centralized logging (EFK or Loki)
5. Create dashboards for key metrics
6. Configure alerts

**Acceptance Criteria**:
- ✓ Prometheus scraping metrics
- ✓ Grafana dashboards show app metrics
- ✓ Logs aggregated and searchable
- ✓ Alerts configured for errors
- ✓ Dapr metrics visible

**Files to Create/Modify**:
- `kubernetes/cloud/monitoring/prometheus.yaml`
- `kubernetes/cloud/monitoring/grafana.yaml`
- `kubernetes/cloud/monitoring/dashboards/`
- `docs/monitoring-setup.md`

---

## C3: CI/CD Pipeline

### Task C3.1: Setup GitHub Actions for CI
**ID**: T-C3.1  
**Priority**: High  
**Estimated Time**: 1.5 hours  
**Prerequisites**: None  
**References**: sp.plan.md §7

**Description**: Create CI pipeline for testing and building

**Steps**:
1. Create `.github/workflows/ci.yml`
2. Set up jobs: lint, test, build
3. Run unit tests on every PR
4. Build Docker images
5. Push images to container registry
6. Run integration tests

**Acceptance Criteria**:
- ✓ Pipeline runs on every PR
- ✓ All tests execute
- ✓ Docker images built and tagged
- ✓ Images pushed to registry
- ✓ Pipeline fails on test failures

**Files to Create/Modify**:
- `.github/workflows/ci.yml`
- `Dockerfile` (optimize for CI)
- `.github/workflows/test.yml`

---

### Task C3.2: Setup GitHub Actions for CD
**ID**: T-C3.2  
**Priority**: High  
**Estimated Time**: 1.5 hours  
**Prerequisites**: T-C3.1, T-C2.2  
**References**: sp.plan.md §7

**Description**: Create CD pipeline for automatic deployment

**Steps**:
1. Create `.github/workflows/deploy.yml`
2. Trigger on push to `main` branch
3. Authenticate with cloud provider
4. Deploy using Helm
5. Run smoke tests
6. Rollback on failure

**Acceptance Criteria**:
- ✓ Auto-deploys on merge to main
- ✓ Uses latest Docker images
- ✓ Helm deployment succeeds
- ✓ Health checks pass
- ✓ Can rollback automatically

**Files to Create/Modify**:
- `.github/workflows/deploy.yml`
- `scripts/smoke-test.sh`
- `docs/cicd-setup.md`

---

# PART D: OBSERVABILITY & DOCUMENTATION

## D1: Finalize Documentation

### Task D1.1: Update README.md
**ID**: T-D1.1  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: All deployment tasks complete  
**References**: Document §Submission Requirements

**Description**: Create comprehensive README

**Sections**:
1. Project overview
2. Architecture diagram
3. Features implemented
4. Tech stack
5. Local setup (Minikube)
6. Cloud deployment guide
7. Environment variables
8. API documentation
9. Testing guide
10. Troubleshooting

**Acceptance Criteria**:
- ✓ Clear, comprehensive documentation
- ✓ Architecture diagram included
- ✓ Setup instructions tested
- ✓ All features documented

**Files to Create/Modify**:
- `README.md`
- `docs/architecture-diagram.png`

---

### Task D1.2: Create CLAUDE.md
**ID**: T-D1.2  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: None  
**References**: Document §AGENTS.md

**Description**: Document instructions for Claude Code

**Content**:
1. How to use Spec-Kit workflow
2. MCP tools available
3. Coding standards
4. Testing requirements
5. Deployment process

**Acceptance Criteria**:
- ✓ Clear instructions for AI agents
- ✓ References AGENTS.md
- ✓ MCP prompts documented

**Files to Create/Modify**:
- `CLAUDE.md`

---

### Task D1.3: Organize Spec Files
**ID**: T-D1.3  
**Priority**: Medium  
**Estimated Time**: 20 minutes  
**Prerequisites**: All spec files created  
**References**: Document §Submission Requirements

**Description**: Organize all specification files in `/specs` folder

**Steps**:
1. Create `/specs` directory
2. Move all spec files there
3. Ensure naming convention: `sp.specify.md`, `sp.plan.md`, `sp.tasks.md`
4. Add `specs/README.md` with overview

**Acceptance Criteria**:
- ✓ All specs in `/specs` folder
- ✓ Consistent naming
- ✓ Overview document present

**Files to Create/Modify**:
- `specs/README.md`
- Move files to `specs/`

---

## D2: Create Demo Video

### Task D2.1: Prepare Demo Script
**ID**: T-D2.1  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: Application fully deployed  
**References**: Document §Submission Requirements

**Description**: Plan 90-second demo video

**Demo Flow** (90 seconds):
- 0-10s: Show deployed app, architecture overview
- 10-30s: Create recurring task via chatbot
- 30-50s: Create task with due date, show reminder
- 50-70s: Add tags, filter tasks, search
- 70-85s: Show Kafka events, Dapr dashboard
- 85-90s: Show cloud deployment

**Acceptance Criteria**:
- ✓ Script covers all major features
- ✓ Fits in 90 seconds
- ✓ Shows spec-driven workflow
- ✓ Demonstrates cloud deployment

**Files to Create/Modify**:
- `docs/demo-script.md`

---

### Task D2.2: Record and Edit Demo Video
**ID**: T-D2.2  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-D2.1  
**References**: Document §Submission Requirements

**Description**: Record demo video

**Steps**:
1. Record screen following script
2. Keep to 90 seconds maximum
3. Edit for clarity and pacing
4. Add text overlays for key points
5. Export and upload

**Acceptance Criteria**:
- ✓ Video ≤ 90 seconds
- ✓ Shows all features
- ✓ Good audio quality
- ✓ Uploaded and shareable

**Deliverable**:
- `demo-video.mp4` (or YouTube link)

---

## D3: Final Testing and Submission

### Task D3.1: End-to-End Testing on Cloud
**ID**: T-D3.1  
**Priority**: High  
**Estimated Time**: 1 hour  
**Prerequisites**: T-C2.2  
**References**: sp.specify.md §8 (Success Metrics)

**Description**: Validate all features on cloud deployment

**Test Checklist**:
- ✓ Create recurring task → next instance appears
- ✓ Set due date → reminder fires
- ✓ Add priority and tags → filtering works
- ✓ Search functionality works
- ✓ All events published to Kafka
- ✓ Microservices processing events
- ✓ No errors in logs
- ✓ Performance meets requirements

**Files to Create/Modify**:
- `tests/e2e/test_production.py`
- `docs/test-results.md`

---

### Task D3.2: Prepare GitHub Repository
**ID**: T-D3.2  
**Priority**: High  
**Estimated Time**: 30 minutes  
**Prerequisites**: All code complete  
**References**: Document §Submission Requirements

**Description**: Finalize GitHub repo for submission

**Checklist**:
- ✓ All code committed
- ✓ `/specs` folder with all spec files
- ✓ CLAUDE.md present
- ✓ README.md complete
- ✓ .gitignore configured (no secrets)
- ✓ LICENSE file
- ✓ Clean commit history
- ✓ Repo is public

**Deliverable**:
- Public GitHub repository URL

---

### Task D3.3: Submit Project
**ID**: T-D3.3  
**Priority**: Critical  
**Estimated Time**: 15 minutes  
**Prerequisites**: All tasks complete  
**References**: Document §Submission Requirements

**Description**: Submit all deliverables

**Submission Includes**:
1. Public GitHub repo URL
2. Deployed application URL (cloud)
3. Demo video (≤ 90 seconds)
4. WhatsApp number for presentation

**Acceptance Criteria**:
- ✓ All items submitted
- ✓ URLs accessible
- ✓ Repository complete
- ✓ Demo video under 90s

---

## Task Summary

**Total Tasks**: 43  
**Estimated Total Time**: ~35-40 hours

**By Category**:
- Part A (Advanced Features): 14 tasks (~15 hours)
- Part B (Minikube Deployment): 10 tasks (~10 hours)
- Part C (Cloud Deployment): 10 tasks (~10 hours)
- Part D (Documentation & Submission): 9 tasks (~5 hours)

**Priority Breakdown**:
- Critical: 1
- High: 28
- Medium: 14

---

**Next Steps**:
1. Review and approve this task breakdown
2. Begin with Part A tasks (can develop locally with Docker)
3. Proceed to Part B for Minikube deployment
4. Finally complete Part C for cloud deployment
5. Submit!

---

**Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: February 9, 2026