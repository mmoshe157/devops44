# Agentic-Ops Architecture

## System Overview

Agentic-Ops is a multi-agent orchestration system that uses LangGraph to coordinate specialized AI agents for DevOps and IT automation tasks.

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│  Dashboard │ Chat │ Workflow Editor │ Task Management │ Health   │
└──────────────────────┬──────────────────────────────────────────┘
                       │ REST API / WebSocket
┌──────────────────────┴──────────────────────────────────────────┐
│                      FastAPI Backend                             │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Task Orchestrator (LangGraph)                 │ │
│  │  ┌──────────┐  ┌────────┐  ┌─────┐  ┌──────┐  ┌───────┐ │ │
│  │  │ Planner  │→ │ DevOps │→ │ IT  │→ │Valid.│→ │ Debug │ │ │
│  │  └──────────┘  └────────┘  └─────┘  └──────┘  └───────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
│         ↓              ↓              ↓             ↓            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Docker  │  │    K8s   │  │Terraform │  │    AD    │  ...  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└─────────────────────────────────────────────────────────────────┘
           ↓                ↓                ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Qdrant    │  │   MinIO/S3   │
│  (Tasks,     │  │  (Pattern    │  │  (Snapshots) │
│   Audit)     │  │  Embeddings) │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Core Components

### 1. LangGraph Orchestrator

**Location**: `backend/app/agents/orchestrator.py`

The orchestrator coordinates all agents using a state machine:

```
Planner → [DevOps/IT] → Validation → Complete
              ↓                           ↑
           Debug ← ← ← ← ← ← ← ← ← ← ← ← ┘
```

**State Flow**:
1. **Planning**: Parse request, find patterns, create plan
2. **Execution**: Route to DevOps or IT agent
3. **Validation**: Verify results
4. **Debug** (if errors): Handle errors, execute rollback

**Key Features**:
- PostgreSQL checkpointer for state persistence
- Automatic routing based on task type
- Error handling with retry logic
- Rollback on failure

### 2. Specialized Agents

#### Planner Agent (`backend/app/agents/planner.py`)

**Responsibilities**:
- Parse natural language requests using Claude Sonnet 4
- Search for similar historical patterns in Qdrant
- Generate detailed execution plans
- Assign steps to appropriate agents

**Example Flow**:
```python
User: "Deploy my app to production"
↓
Planner:
1. Search patterns: "deployment + production"
2. Match pattern: "deploy-web-app" (similarity: 0.92)
3. Create plan:
   - Pull latest code from Git
   - Build Docker image
   - Push to registry
   - Update K8s deployment
   - Verify health checks
4. Assign: All steps → DevOps Agent
```

#### DevOps Agent (`backend/app/agents/devops.py`)

**Tools**:
- Docker: Build, run, push images
- Kubernetes: Apply manifests, manage resources
- Terraform: Infrastructure as code
- Helm: Chart management
- Ansible: Configuration management
- Git: Version control

**Execution Pattern**:
```python
for step in execution_plan:
    if step.requires_snapshot:
        create_snapshot()

    result = execute_tool(step.tool, step.command)

    if result.error:
        break

    store_result(step.id, result)
```

#### IT Agent (`backend/app/agents/it_agent.py`)

**Tools**:
- Active Directory: User/group management
- Microsoft 365: Mailbox, license management
- LDAP: Directory operations
- ServiceNow: Ticket management

**Example**: Bulk user creation
```python
"Create 50 AD users from CSV"
→ IT Agent:
   1. Read CSV file
   2. For each user:
      - Create AD account
      - Add to groups
      - Create M365 mailbox
      - Assign license
   3. Generate report
```

#### Validation Agent (`backend/app/agents/validation.py`)

**Responsibilities**:
- Verify each step executed successfully
- Run step-specific validation rules
- Determine if rollback is needed
- Mark task as completed or failed

#### Debug Agent (`backend/app/agents/debug.py`)

**Responsibilities**:
- Analyze errors and failures
- Execute automatic rollback (if enabled)
- Apply snapshots in reverse order
- Log debug information

### 3. Pattern Learning System

**Components**:
- **Qdrant**: Vector database for embeddings
- **OpenAI**: Generate embeddings from task descriptions
- **Pattern Service**: Match and store patterns

**Learning Flow**:
```
Task Completed Successfully
↓
Extract pattern:
- Description embedding
- Execution plan template
- Success metrics
↓
Store in Qdrant + PostgreSQL
↓
Available for future matches
```

**Matching**:
```python
New task: "Deploy API to staging"
↓
1. Generate embedding
2. Qdrant similarity search (threshold: 0.85)
3. Find: "Deploy API to production" (score: 0.91)
4. Adapt template for staging
```

### 4. Snapshot & Rollback System

**Storage**: MinIO/S3

**Snapshot Types**:
- Terraform state
- Kubernetes manifests
- Docker images/configs
- File system state
- Database backups

**Rollback Process**:
```
Task Fails
↓
Debug Agent triggered
↓
Retrieve snapshots (reverse order)
↓
For each snapshot:
  - Load from S3
  - Execute rollback commands
  - Verify state restored
↓
Update audit log
```

### 5. Database Schema

**PostgreSQL Tables**:

```sql
-- Tasks
tasks (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    type ENUM(devops, it, hybrid),
    status ENUM(...),
    execution_plan JSON,
    results JSON,
    user_id UUID REFERENCES users(id),
    pattern_id UUID REFERENCES patterns(id),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- Patterns
patterns (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    qdrant_point_id VARCHAR(100),
    template JSON,
    parameters JSON,
    success_rate FLOAT,
    usage_count INT,
    created_at TIMESTAMP
)

-- Snapshots
snapshots (
    id UUID PRIMARY KEY,
    task_id UUID REFERENCES tasks(id),
    s3_path VARCHAR(500),
    snapshot_type VARCHAR(50),
    affected_resources JSON,
    rollback_commands JSON,
    created_at TIMESTAMP
)

-- Audit Logs
audit_logs (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    task_id UUID REFERENCES tasks(id),
    action VARCHAR(100),
    resource_type VARCHAR(100),
    before_state JSON,
    after_state JSON,
    result VARCHAR(50),
    ip_address VARCHAR(45),
    created_at TIMESTAMP
)
```

## API Architecture

### REST Endpoints

```
POST   /api/v1/tasks              Create task
GET    /api/v1/tasks              List tasks
GET    /api/v1/tasks/{id}         Get task details
POST   /api/v1/tasks/{id}/cancel  Cancel task

GET    /api/v1/health             System health
GET    /api/v1/health/components/{name}  Component health

POST   /api/v1/patterns/search    Find similar patterns
GET    /api/v1/patterns           List patterns

GET    /api/v1/snapshots          List snapshots
POST   /api/v1/snapshots/{id}/rollback  Execute rollback

POST   /api/v1/token              Login
POST   /api/v1/register           Register user
```

### WebSocket Endpoints

```
WS     /api/v1/tasks/{id}/stream  Real-time task updates
```

## Data Flow Example

### Example: "Deploy my app to production"

1. **User Request** (Frontend)
   ```javascript
   POST /api/v1/tasks
   { description: "Deploy my app to production", type: "devops" }
   ```

2. **Task Creation** (API)
   - Create Task record (status: pending)
   - Queue for orchestrator
   - Return task ID

3. **Orchestrator** (LangGraph)
   - Load task state
   - Route to Planner Agent

4. **Planner Agent**
   - Call Claude Sonnet 4:
     ```
     "Parse this task and create execution plan:
      Deploy my app to production"
     ```
   - Search Qdrant for similar patterns
   - Create execution plan (5 steps)
   - Update state, route to DevOps Agent

5. **DevOps Agent**
   - Step 1: Create snapshot → MinIO
   - Step 2: Git pull → Git tool
   - Step 3: Docker build → Docker tool
   - Step 4: K8s apply → Kubernetes tool
   - Step 5: Health check → Kubernetes tool
   - All success → Route to Validation

6. **Validation Agent**
   - Verify all steps completed
   - Check health endpoints
   - Mark task as completed

7. **Response** (Frontend)
   - Task status: completed
   - View results and logs
   - Download reports

## Performance Considerations

### Scalability

- **Horizontal**: Run multiple API instances behind load balancer
- **Vertical**: Adjust worker counts (Uvicorn workers)
- **Async**: All I/O operations are async
- **Caching**: Redis for frequently accessed data

### Rate Limiting

Claude API limits:
- 50 requests/minute
- 40,000 tokens/minute

Implemented via Redis-based rate limiter.

### Monitoring

- **Prometheus**: Metrics collection
- **Grafana**: Visualization
- **Structured Logging**: JSON logs for analysis
- **Health Checks**: Every 5 minutes

## Security Architecture

### Authentication

- JWT tokens (configurable expiration)
- OAuth2 compatible
- Password hashing with bcrypt

### Authorization

- Role-based access control (RBAC)
- Roles: admin, user, viewer
- Resource-level permissions

### Secrets Management

- HashiCorp Vault for credentials
- Environment variables for config
- Never store secrets in database

### Audit Trail

- Immutable audit logs
- Track all actions with user, IP, timestamp
- 1-year retention minimum
- Export for SIEM integration

## Next Steps

- Read [DEPLOYMENT.md](./DEPLOYMENT.md) for production setup
- See [FRONTEND_GUIDE.md](./FRONTEND_GUIDE.md) for UI development
- Check [API_EXAMPLES.md](./API_EXAMPLES.md) for usage examples
