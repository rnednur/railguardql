# RailGuardQL

**Text2SQL Learning Framework with Agentic Context Engineering (ACE) and ChainPoll**

RailGuardQL is a sophisticated Text2SQL improvement framework that generates multiple SQL candidates using diverse context strategies, transparently scores them, enables human-in-the-loop feedback, and automatically extracts reusable DSL rules to iteratively enhance accuracy.

---

## 🎯 Core Features

- **3-Run Diversity**: Generate 3 SQL candidates with different strategies (schema-first, example-first, rule-first)
- **Transparent Scoring**: 7-metric evaluation system (execution, schema validity, rule adherence, consistency, etc.)
- **Rule Learning Loop**: Auto-extract DSL rules from winning patterns (synonyms, joins, filters, aggregations)
- **Stability Verification**: Rerun with new rules until convergence
- **Regression Testing**: Validate rule changes against historical queries
- **nl_cache Integration**: Retrieve examples and save approved SQLs to nl_cache_framework
- **Rich Analytics**: Track poll success rates, rule effectiveness, strategy performance

---

## 📋 Quick Links

- **[Requirements Document](REQUIREMENTS.md)**: Complete functional and technical requirements
- **[Project Structure](PROJECT_STRUCTURE.md)**: Detailed codebase layout and architecture
- **[API Specification](API_SPECIFICATION.md)**: Full REST API documentation with examples

---

## 🏗️ Architecture

### Technology Stack

**Backend**:
- FastAPI 0.104+ (Python 3.11+)
- PostgreSQL 15+ with pgvector
- SQLAlchemy 2.0
- Celery + Redis (async tasks)
- Sentence-Transformers (embeddings)
- sqlglot (SQL parsing)

**Frontend**:
- React 18 + TypeScript
- Vite (build tool)
- Radix UI + TailwindCSS
- TanStack Query (state management)
- Monaco Editor (SQL editing)
- Recharts (analytics)

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend                          │
│  (3-Run UI, Rule Management, Analytics Dashboard)           │
└────────────────────┬────────────────────────────────────────┘
                     │ REST API (JWT)
┌────────────────────▼────────────────────────────────────────┐
│                  FastAPI Backend                            │
│  ┌─────────────────┐  ┌──────────────┐  ┌────────────────┐ │
│  │ SQL Generator   │  │ Rule         │  │ Regression     │ │
│  │ (3 strategies)  │  │ Extractor    │  │ Tester         │ │
│  └─────────────────┘  └──────────────┘  └────────────────┘ │
└─────────────────────┬───────────────────────┬───────────────┘
                      │                       │
         ┌────────────▼────────┐   ┌─────────▼──────────┐
         │ PostgreSQL+pgvector │   │ Redis (Celery)     │
         │ (polls, rules, etc) │   │ (async tasks)      │
         └─────────────────────┘   └────────────────────┘
                      │
         ┌────────────▼─────────────────────────────────┐
         │  External APIs                               │
         │  • Text2SQL (placeholder)                    │
         │  • nl_cache_framework (recipe retrieval)     │
         └──────────────────────────────────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites

- **Docker & Docker Compose** (recommended)
- OR:
  - Python 3.11+
  - Node.js 20+
  - PostgreSQL 15+ with pgvector extension
  - Redis 7+

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/railguardql.git
cd railguardql

# Configure environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# Edit .env files with your configuration

# Start all services
docker-compose up -d

# Initialize database
docker-compose exec backend python scripts/init_db.py
docker-compose exec backend python scripts/seed_data.py

# Access application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Configure environment
cp .env.example .env
# Edit .env with your database and API credentials

# Initialize database
alembic upgrade head
python scripts/seed_data.py

# Start API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In another terminal: Start Celery worker
celery -A app.tasks.celery_app worker -l info
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with backend API URL

# Start development server
npm run dev

# Access at http://localhost:3000
```

---

## 🎮 Usage Examples

### 1. Generate SQL with 3 Candidates

```bash
curl -X POST http://localhost:8000/api/v1/chainpoll/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "catalog_id": "catalog-uuid",
    "question": "What was total revenue by region last quarter?",
    "use_rules": true,
    "use_cache": true
  }'
```

**Response**: 3 SQL candidates with scores, diagnostics, and auto-selected winner.

### 2. Submit Feedback and Get Rule Suggestions

```bash
curl -X POST http://localhost:8000/api/v1/chainpoll/{poll_id}/feedback \
  -H "Authorization: Bearer <token>" \
  -d '{
    "user_selected_candidate_id": "candidate-uuid",
    "user_comment": "Candidate 1 correctly applied time filter",
    "propose_rules": true
  }'
```

**Response**: 1-5 auto-extracted rule suggestions with coverage estimates.

### 3. Apply Rules and Rerun for Stability

```bash
curl -X POST http://localhost:8000/api/v1/chainpoll/rules/apply \
  -H "Authorization: Bearer <token>" \
  -d '{
    "catalog_id": "catalog-uuid",
    "poll_id": "poll-uuid",
    "rule_suggestions": [
      {"suggestion_id": "rule-uuid", "action": "accept_publish"}
    ],
    "run_regression": true
  }'
```

**Response**: Regression results + new poll generation with updated rules.

---

## 🧪 Development

### Run Tests

```bash
# Backend
cd backend
pytest tests/ -v --cov=app --cov-report=html

# Frontend
cd frontend
npm run test
npm run test:e2e
```

### Code Quality

```bash
# Backend
black .
isort .
mypy app/ cli/
flake8 app/

# Frontend
npm run lint
npm run format
```

### Database Migrations

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 📊 Example Workflow

### Scenario: Improving "Revenue by Region" Queries

**Step 1**: User asks question
```
"What was total revenue by region for last quarter?"
```

**Step 2**: System generates 3 candidates
- **Candidate A** (schema-first): Uses DATE_TRUNC('quarter', ...) ✅
- **Candidate B** (example-first): Uses hardcoded '2024-07-01' ❌
- **Candidate C** (rule-first): References non-existent table ❌

**Step 3**: Auto-scoring selects Candidate A as winner (score: 6.42/7.0)

**Step 4**: User confirms selection, system suggests rules:
```dsl
TIME_GRAIN keyword "quarter" -> DATE_TRUNC('quarter', {date_col});
AGG_HINT metric "revenue" -> SUM(orders.total) unit USD;
```

**Step 5**: User publishes rules, system runs regression (15 tests, all pass)

**Step 6**: System reruns with new rules → stable after 2 reruns

**Step 7**: Approved SQL saved to nl_cache_framework for future retrieval

---

## 🔧 Configuration

### Backend Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/railguardql

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-min-32-chars
JWT_EXPIRE_MINUTES=60

# External APIs
TEXT2SQL_API_URL=https://api.your-text2sql-provider.com/v1
TEXT2SQL_API_KEY=your-api-key
NL_CACHE_API_URL=https://your-nl-cache.com/v1
NL_CACHE_API_KEY=your-cache-key

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Frontend Environment Variables

```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_ENABLE_ANALYTICS=true
```

---

## 📚 Documentation

### Core Concepts

**ChainPoll**: Multi-candidate polling system that generates diverse SQL options and transparently selects the best one.

**Context Strategies**:
1. **Schema-First**: Emphasize schema structure, join graph, minimal examples
2. **Example-First**: Prioritize cached examples, condensed schema
3. **Rule-First**: Business rules and constraints upfront

**DSL Rules**: Domain-specific language for codifying SQL generation patterns:
- **SYNONYM**: Map business terms → columns (`"revenue" -> orders.total`)
- **JOIN_HINT**: Preferred join paths (`orders → line_items → products`)
- **AGG_HINT**: Aggregation patterns (`"customer_count" -> COUNT(DISTINCT customer_id)`)
- **DEFAULT_FILTER**: Auto-applied filters (`is_test = false`)
- **DISALLOW**: Block sensitive columns (`customers.ssn`)
- **TIME_GRAIN**: Time bucketing (`"weekly" -> DATE_TRUNC('week', ...)`)

**Stability Criteria**: Poll is stable when:
- Winner unchanged for 2+ consecutive reruns
- Score variance < 0.08
- exec_success = 1.0, rule_adherence ≥ 0.95

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **Full Specification**: [API_SPECIFICATION.md](API_SPECIFICATION.md)

---

## 🔐 Security

- **Authentication**: JWT tokens with 1-hour expiry
- **Authorization**: Role-based access control (Viewer, Contributor, Approver, Admin)
- **SQL Execution**: Read-only connections, auto-LIMIT 1000, 30s timeout
- **PII Protection**: DISALLOW rules for sensitive columns
- **Rate Limiting**: 100 req/min per user

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes and add tests
4. Run code quality checks (`black`, `mypy`, `eslint`)
5. Commit with conventional commits (`feat:`, `fix:`, `docs:`)
6. Push and create a Pull Request

### Development Roadmap

**Phase 1 (Weeks 1-4)**: MVP - Basic 3-candidate generation + scoring
**Phase 2 (Weeks 5-7)**: Rule extraction + management
**Phase 3 (Weeks 8-10)**: Stability checks + regression testing
**Phase 4 (Weeks 11-13)**: nl_cache integration + analytics
**Phase 5 (Weeks 14-16)**: Production polish + deployment

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- **Agentic Context Engineering (ACE)**: Framework for iterative LLM prompting
- **nl_cache_framework**: Recipe-driven caching system ([GitHub](https://github.com/rnednur/nl_cache_framework))
- **sqlglot**: Multi-dialect SQL parser
- **pgvector**: PostgreSQL vector similarity search

---

## 📧 Support

- **Documentation**: See `docs/` directory
- **Issues**: [GitHub Issues](https://github.com/yourusername/railguardql/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/railguardql/discussions)

---

## 🎯 Project Status

**Current Version**: 1.0.0 (Initial Release)

**Roadmap**:
- [x] Requirements documentation
- [x] Project structure definition
- [x] API specification
- [ ] Phase 1: MVP implementation (in progress)
- [ ] Phase 2: Rule extraction
- [ ] Phase 3: Stability & regression
- [ ] Phase 4: Integrations & analytics
- [ ] Phase 5: Production deployment

---

Built with ❤️ for the Text2SQL community
