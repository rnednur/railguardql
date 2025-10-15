# RailGuardQL - Project Structure

## Repository Layout

```
railguardql/
├── backend/                      # FastAPI Python backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Configuration management
│   │   ├── dependencies.py      # Shared dependencies (DB session, auth)
│   │   │
│   │   ├── api/                 # API layer
│   │   │   ├── __init__.py
│   │   │   ├── deps.py          # Route dependencies
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py    # Main API router
│   │   │       └── endpoints/
│   │   │           ├── __init__.py
│   │   │           ├── auth.py          # Authentication endpoints
│   │   │           ├── chainpoll.py     # ChainPoll generation endpoints
│   │   │           ├── rules.py         # Rule management endpoints
│   │   │           ├── catalogs.py      # Schema catalog endpoints
│   │   │           ├── analytics.py     # Analytics endpoints
│   │   │           └── users.py         # User management endpoints
│   │   │
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── base.py          # Base model with common fields
│   │   │   ├── user.py
│   │   │   ├── catalog.py
│   │   │   ├── poll_round.py
│   │   │   ├── poll_candidate.py
│   │   │   ├── poll_score.py
│   │   │   ├── poll_decision.py
│   │   │   ├── rule_definition.py
│   │   │   ├── rule_suggestion.py
│   │   │   └── stability_check.py
│   │   │
│   │   ├── schemas/             # Pydantic schemas (request/response)
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── catalog.py
│   │   │   ├── chainpoll.py
│   │   │   ├── rule.py
│   │   │   └── analytics.py
│   │   │
│   │   ├── services/            # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py          # JWT, password hashing
│   │   │   ├── sql_generator.py         # 3-strategy SQL generation
│   │   │   ├── scorer.py                # Multi-metric scoring
│   │   │   ├── rule_extractor.py        # Auto-extract DSL rules
│   │   │   ├── dsl_validator.py         # Parse and validate DSL
│   │   │   ├── stability_checker.py     # Rerun convergence logic
│   │   │   ├── regression_tester.py     # Historical query testing
│   │   │   ├── embedding_service.py     # Sentence transformers
│   │   │   ├── sql_parser.py            # sqlglot wrapper
│   │   │   ├── text2sql_client.py       # Placeholder Text2SQL API client
│   │   │   └── nlcache_client.py        # nl_cache_framework API client
│   │   │
│   │   ├── tasks/               # Celery async tasks
│   │   │   ├── __init__.py
│   │   │   ├── celery_app.py    # Celery configuration
│   │   │   ├── generation.py    # Background SQL generation
│   │   │   ├── regression.py    # Regression testing tasks
│   │   │   └── embedding.py     # Batch embedding generation
│   │   │
│   │   ├── db/                  # Database utilities
│   │   │   ├── __init__.py
│   │   │   ├── session.py       # SQLAlchemy session factory
│   │   │   ├── base.py          # Declarative base
│   │   │   └── init_db.py       # Database initialization
│   │   │
│   │   ├── core/                # Core utilities
│   │   │   ├── __init__.py
│   │   │   ├── security.py      # Password hashing, JWT
│   │   │   ├── logging.py       # Structured logging setup
│   │   │   └── exceptions.py    # Custom exceptions
│   │   │
│   │   └── utils/               # Helper utilities
│   │       ├── __init__.py
│   │       ├── sql_executor.py  # Safe read-only SQL execution
│   │       ├── ast_comparator.py # SQL AST normalization/comparison
│   │       └── encryption.py    # Connection string encryption
│   │
│   ├── tests/                   # Backend tests
│   │   ├── __init__.py
│   │   ├── conftest.py          # Pytest fixtures
│   │   ├── test_api/
│   │   │   ├── test_auth.py
│   │   │   ├── test_chainpoll.py
│   │   │   ├── test_rules.py
│   │   │   └── test_catalogs.py
│   │   ├── test_services/
│   │   │   ├── test_sql_generator.py
│   │   │   ├── test_scorer.py
│   │   │   ├── test_rule_extractor.py
│   │   │   └── test_dsl_validator.py
│   │   └── test_utils/
│   │       ├── test_sql_parser.py
│   │       └── test_ast_comparator.py
│   │
│   ├── migrations/              # Alembic database migrations
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── scripts/                 # Utility scripts
│   │   ├── init_db.py           # Database initialization
│   │   ├── seed_data.py         # Sample data seeding
│   │   └── run_migration.py     # Migration runner
│   │
│   ├── .env.example             # Environment variable template
│   ├── .gitignore
│   ├── Dockerfile
│   ├── requirements.txt         # Python dependencies
│   ├── requirements-dev.txt     # Development dependencies
│   ├── pytest.ini
│   ├── mypy.ini
│   └── pyproject.toml           # Black, isort config
│
├── frontend/                    # React TypeScript frontend
│   ├── public/
│   │   ├── favicon.ico
│   │   └── logo.svg
│   │
│   ├── src/
│   │   ├── main.tsx             # Application entry point
│   │   ├── App.tsx              # Root component with routing
│   │   ├── vite-env.d.ts
│   │   │
│   │   ├── assets/              # Static assets
│   │   │   ├── styles/
│   │   │   │   └── globals.css  # Global styles, Tailwind imports
│   │   │   └── images/
│   │   │
│   │   ├── components/          # React components
│   │   │   ├── common/          # Reusable UI components
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Badge.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Textarea.tsx
│   │   │   │   ├── Select.tsx
│   │   │   │   ├── Checkbox.tsx
│   │   │   │   ├── RadioGroup.tsx
│   │   │   │   ├── Dialog.tsx
│   │   │   │   ├── Drawer.tsx
│   │   │   │   ├── Tooltip.tsx
│   │   │   │   ├── Popover.tsx
│   │   │   │   ├── Accordion.tsx
│   │   │   │   ├── Tabs.tsx
│   │   │   │   ├── Progress.tsx
│   │   │   │   └── Spinner.tsx
│   │   │   │
│   │   │   ├── layout/          # Layout components
│   │   │   │   ├── Header.tsx
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   └── PageLayout.tsx
│   │   │   │
│   │   │   ├── auth/            # Authentication components
│   │   │   │   ├── LoginForm.tsx
│   │   │   │   ├── RegisterForm.tsx
│   │   │   │   └── ProtectedRoute.tsx
│   │   │   │
│   │   │   ├── chainpoll/       # ChainPoll feature components
│   │   │   │   ├── ThreeRunView.tsx          # Main 3-candidate view
│   │   │   │   ├── CandidateCard.tsx         # Single SQL candidate
│   │   │   │   ├── ScoreBar.tsx              # Score breakdown visualization
│   │   │   │   ├── ResultPreview.tsx         # Query result table
│   │   │   │   ├── DiagnosticsView.tsx       # Diagnostics accordion
│   │   │   │   ├── RulesFiredList.tsx        # Rules applied checklist
│   │   │   │   ├── JoinPathDiagram.tsx       # Join visualization
│   │   │   │   ├── FeedbackPanel.tsx         # User feedback form
│   │   │   │   ├── ProposeRuleDrawer.tsx     # Rule suggestion drawer
│   │   │   │   ├── RuleSuggestionCard.tsx    # Single rule suggestion
│   │   │   │   ├── StabilityMeter.tsx        # Convergence indicator
│   │   │   │   └── QuestionPanel.tsx         # Question input
│   │   │   │
│   │   │   ├── rules/           # Rule management components
│   │   │   │   ├── RulesList.tsx
│   │   │   │   ├── RuleCard.tsx
│   │   │   │   ├── RuleDetailModal.tsx
│   │   │   │   ├── CreateRuleForm.tsx
│   │   │   │   ├── DSLEditor.tsx             # Monaco wrapper for DSL
│   │   │   │   └── RuleFilters.tsx
│   │   │   │
│   │   │   ├── catalogs/        # Catalog management components
│   │   │   │   ├── CatalogsList.tsx
│   │   │   │   ├── CatalogCard.tsx
│   │   │   │   ├── CreateCatalogForm.tsx
│   │   │   │   ├── SchemaViewer.tsx          # Table/column tree
│   │   │   │   ├── ERDiagram.tsx             # Entity-relationship diagram
│   │   │   │   └── TestConnectionButton.tsx
│   │   │   │
│   │   │   ├── analytics/       # Analytics components
│   │   │   │   ├── MetricsGrid.tsx
│   │   │   │   ├── PollSuccessChart.tsx
│   │   │   │   ├── StrategyWinRateChart.tsx
│   │   │   │   ├── RuleUsageChart.tsx
│   │   │   │   └── FailingQueriesTable.tsx
│   │   │   │
│   │   │   └── editors/         # Code editors
│   │   │       ├── MonacoSqlEditor.tsx
│   │   │       └── JsonViewer.tsx
│   │   │
│   │   ├── pages/               # Page components
│   │   │   ├── HomePage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── PollGenerationPage.tsx
│   │   │   ├── PollDetailPage.tsx
│   │   │   ├── RulesPage.tsx
│   │   │   ├── CatalogsPage.tsx
│   │   │   ├── AnalyticsPage.tsx
│   │   │   └── SettingsPage.tsx
│   │   │
│   │   ├── hooks/               # Custom React hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useChainPoll.ts
│   │   │   ├── useGenerateSqlMulti.ts
│   │   │   ├── useSubmitFeedback.ts
│   │   │   ├── useApplyRules.ts
│   │   │   ├── useStabilityCheck.ts
│   │   │   ├── useRules.ts
│   │   │   ├── useCatalogs.ts
│   │   │   ├── useAnalytics.ts
│   │   │   └── useLocalStorage.ts
│   │   │
│   │   ├── services/            # API clients
│   │   │   ├── api.ts           # Axios instance with interceptors
│   │   │   ├── auth.service.ts
│   │   │   ├── chainpoll.service.ts
│   │   │   ├── rules.service.ts
│   │   │   ├── catalogs.service.ts
│   │   │   └── analytics.service.ts
│   │   │
│   │   ├── store/               # State management (if needed beyond React Query)
│   │   │   ├── authStore.ts     # Zustand store for auth state
│   │   │   └── uiStore.ts       # UI preferences (theme, sidebar)
│   │   │
│   │   ├── types/               # TypeScript types
│   │   │   ├── api.types.ts     # API request/response types
│   │   │   ├── poll.types.ts
│   │   │   ├── rule.types.ts
│   │   │   ├── catalog.types.ts
│   │   │   └── user.types.ts
│   │   │
│   │   ├── utils/               # Utility functions
│   │   │   ├── format.ts        # Date, number formatting
│   │   │   ├── validation.ts    # Form validation
│   │   │   ├── sql-utils.ts     # SQL formatting
│   │   │   └── colors.ts        # Color palette helpers
│   │   │
│   │   ├── config/              # Configuration
│   │   │   ├── constants.ts     # App constants
│   │   │   └── routes.ts        # Route definitions
│   │   │
│   │   └── lib/                 # Third-party library configs
│   │       ├── queryClient.ts   # TanStack Query configuration
│   │       └── monaco.ts        # Monaco Editor setup
│   │
│   ├── tests/                   # Frontend tests
│   │   ├── setup.ts
│   │   ├── components/
│   │   │   ├── CandidateCard.test.tsx
│   │   │   ├── ScoreBar.test.tsx
│   │   │   └── RuleSuggestionCard.test.tsx
│   │   ├── hooks/
│   │   │   └── useChainPoll.test.ts
│   │   └── e2e/
│   │       ├── poll-generation.spec.ts
│   │       └── rule-management.spec.ts
│   │
│   ├── .env.example
│   ├── .eslintrc.cjs
│   ├── .gitignore
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── vitest.config.ts
│
├── docker-compose.yml           # Development environment
├── docker-compose.prod.yml      # Production environment
├── .github/
│   └── workflows/
│       ├── backend-tests.yml    # Backend CI
│       ├── frontend-tests.yml   # Frontend CI
│       └── deploy.yml           # Deployment pipeline
│
├── docs/                        # Documentation
│   ├── api/                     # API documentation
│   │   ├── authentication.md
│   │   ├── chainpoll.md
│   │   ├── rules.md
│   │   └── catalogs.md
│   ├── guides/
│   │   ├── getting-started.md
│   │   ├── rule-writing.md
│   │   └── deployment.md
│   └── architecture/
│       ├── system-design.md
│       └── database-schema.md
│
├── scripts/                     # Project-level scripts
│   ├── setup.sh                 # Initial project setup
│   ├── dev.sh                   # Start development environment
│   └── backup.sh                # Database backup script
│
├── .gitignore
├── README.md
├── REQUIREMENTS.md              # This requirements document
├── PROJECT_STRUCTURE.md         # This file
├── CHANGELOG.md
└── LICENSE
```

---

## Technology Stack Details

### Backend Dependencies (requirements.txt)

```txt
# Core Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Database
sqlalchemy==2.0.23
alembic==1.13.0
psycopg2-binary==2.9.9
pgvector==0.2.3

# Async Tasks
celery==5.3.4
redis==5.0.1

# AI/ML
sentence-transformers==2.2.2
torch==2.1.1

# SQL Parsing
sqlglot==20.0.0

# Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# HTTP Client
httpx==0.25.2
aiohttp==3.9.1

# Utilities
python-dotenv==1.0.0
python-dateutil==2.8.2
cryptography==41.0.7

# Observability
prometheus-client==0.19.0
structlog==23.2.0
```

### Backend Dev Dependencies (requirements-dev.txt)

```txt
# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
pytest-mock==3.12.0
faker==20.1.0

# Code Quality
black==23.11.0
isort==5.12.0
mypy==1.7.1
flake8==6.1.0
pylint==3.0.3

# Type Stubs
types-redis==4.6.0.11
types-python-dateutil==2.8.19.14
```

---

### Frontend Dependencies (package.json)

```json
{
  "name": "railguardql-frontend",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0",
    "test": "vitest",
    "test:e2e": "playwright test",
    "format": "prettier --write \"src/**/*.{ts,tsx,css,md}\""
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",

    "@tanstack/react-query": "^5.10.0",
    "@tanstack/react-query-devtools": "^5.10.0",

    "@radix-ui/react-accordion": "^1.1.2",
    "@radix-ui/react-alert-dialog": "^1.0.5",
    "@radix-ui/react-checkbox": "^1.0.4",
    "@radix-ui/react-dialog": "^1.0.5",
    "@radix-ui/react-dropdown-menu": "^2.0.6",
    "@radix-ui/react-label": "^2.0.2",
    "@radix-ui/react-popover": "^1.0.7",
    "@radix-ui/react-radio-group": "^1.1.3",
    "@radix-ui/react-select": "^2.0.0",
    "@radix-ui/react-separator": "^1.0.3",
    "@radix-ui/react-slider": "^1.1.2",
    "@radix-ui/react-switch": "^1.0.3",
    "@radix-ui/react-tabs": "^1.0.4",
    "@radix-ui/react-toast": "^1.1.5",
    "@radix-ui/react-tooltip": "^1.0.7",

    "@monaco-editor/react": "^4.6.0",
    "monaco-editor": "^0.45.0",

    "recharts": "^2.10.3",

    "axios": "^1.6.2",
    "zustand": "^4.4.7",
    "clsx": "^2.0.0",
    "date-fns": "^2.30.0",
    "lucide-react": "^0.294.0",
    "tailwind-merge": "^2.1.0",
    "class-variance-authority": "^0.7.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.42",
    "@types/react-dom": "^18.2.17",
    "@typescript-eslint/eslint-plugin": "^6.13.1",
    "@typescript-eslint/parser": "^6.13.1",
    "@vitejs/plugin-react": "^4.2.1",

    "vite": "^5.0.5",
    "typescript": "^5.3.2",

    "tailwindcss": "^3.3.6",
    "postcss": "^8.4.32",
    "autoprefixer": "^10.4.16",

    "eslint": "^8.54.0",
    "eslint-plugin-react-hooks": "^4.6.0",
    "eslint-plugin-react-refresh": "^0.4.4",
    "prettier": "^3.1.0",
    "prettier-plugin-tailwindcss": "^0.5.9",

    "vitest": "^1.0.4",
    "@vitest/ui": "^1.0.4",
    "@testing-library/react": "^14.1.2",
    "@testing-library/jest-dom": "^6.1.5",
    "@testing-library/user-event": "^14.5.1",

    "@playwright/test": "^1.40.1",
    "@axe-core/playwright": "^4.8.2"
  }
}
```

---

## Database Schema Visual

```mermaid
erDiagram
    User ||--o{ PollRound : creates
    User ||--o{ RuleDefinition : creates
    Catalog ||--o{ PollRound : contains
    Catalog ||--o{ RuleDefinition : contains

    PollRound ||--o{ PollCandidate : generates
    PollRound ||--o{ RuleSuggestion : produces
    PollRound ||--|| PollDecision : has
    PollRound ||--o{ StabilityCheck : tracks

    PollCandidate ||--|| PollScore : scored_by
    PollCandidate ||--o{ PollDecision : selected_in

    RuleSuggestion ||--o| RuleDefinition : becomes

    User {
        uuid id PK
        string email UK
        string name
        enum role
        string hashed_password
        bool is_active
        timestamp created_at
    }

    Catalog {
        uuid id PK
        string name
        jsonb schema_json
        string dialect
        timestamp created_at
    }

    PollRound {
        uuid id PK
        uuid catalog_id FK
        string question
        jsonb diversity_config
        int playbook_version
        int ruleset_version
        enum status
        timestamp created_at
    }

    PollCandidate {
        uuid id PK
        uuid poll_round_id FK
        text sql_text
        enum context_strategy
        jsonb diagnostics
        jsonb result_preview
    }

    PollScore {
        uuid id PK
        uuid candidate_id FK
        float exec_success
        float rule_adherence
        float schema_validity
        float total_score
    }

    PollDecision {
        uuid id PK
        uuid poll_round_id FK
        uuid winner_candidate_id FK
        uuid user_selected_candidate_id FK
        text user_comment
        jsonb explanation
    }

    RuleDefinition {
        uuid id PK
        uuid catalog_id FK
        enum rule_type
        text dsl_text
        int priority
        enum status
        int version
    }

    RuleSuggestion {
        uuid id PK
        uuid poll_round_id FK
        enum rule_type
        text dsl_text
        text rationale
        jsonb coverage_estimate
        enum status
    }

    StabilityCheck {
        uuid id PK
        uuid poll_round_id FK
        int rerun_count
        bool stable
        jsonb metrics
    }
```

---

## Environment Variables

### Backend (.env)

```bash
# Application
APP_NAME=RailGuardQL
APP_VERSION=1.0.0
DEBUG=false
ENVIRONMENT=production

# API
API_HOST=0.0.0.0
API_PORT=8000
API_PREFIX=/api/v1

# Database
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/railguardql
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# Security
SECRET_KEY=your-secret-key-here-min-32-chars
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
ENCRYPTION_KEY=your-fernet-key-here

# External APIs
TEXT2SQL_API_URL=https://api.placeholder-text2sql.com/v1
TEXT2SQL_API_KEY=your-text2sql-api-key
NL_CACHE_API_URL=https://your-nl-cache-instance.com/v1
NL_CACHE_API_KEY=your-nl-cache-api-key

# AI/ML
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=cpu

# SQL Execution
SQL_EXEC_TIMEOUT_SECONDS=30
SQL_EXEC_MAX_ROWS=1000

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# CORS
CORS_ORIGINS=http://localhost:3000,https://app.railguardql.com

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
```

### Frontend (.env)

```bash
# API Configuration
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000

# Application
VITE_APP_NAME=RailGuardQL
VITE_APP_VERSION=1.0.0

# Features
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_LLM_JUDGE=false

# Development
VITE_DEV_MODE=false
```

---

## Docker Configuration

### Backend Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/
COPY migrations/ ./migrations/
COPY scripts/ ./scripts/

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```dockerfile
FROM node:20-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 3000

CMD ["nginx", "-g", "daemon off;"]
```

---

## Getting Started Commands

```bash
# Clone repository
git clone https://github.com/yourusername/railguardql.git
cd railguardql

# Start development environment (Docker Compose)
docker-compose up -d

# OR manual setup:

# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
# Edit .env with your configuration
alembic upgrade head
python scripts/seed_data.py
uvicorn app.main:app --reload

# In another terminal - Celery worker
celery -A app.tasks.celery_app worker -l info

# Frontend
cd frontend
npm install
cp .env.example .env
# Edit .env with your configuration
npm run dev
```

---

## Next Steps

1. **Initialize Git Repository**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: RailGuardQL project structure"
   ```

2. **Create GitHub Repository**: Push to `https://github.com/yourusername/railguardql`

3. **Set Up CI/CD**: Configure GitHub Actions for automated testing

4. **Begin Development**: Start with Phase 1 (MVP Foundation) from REQUIREMENTS.md

5. **Configure External Integrations**:
   - Set up Text2SQL API access
   - Configure nl_cache_framework connection
   - Set up PostgreSQL with pgvector extension
