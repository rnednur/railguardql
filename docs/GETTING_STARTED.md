# Getting Started with RailGuardQL

This guide will help you set up and run RailGuardQL locally.

---

## Prerequisites

Choose one of the following setup methods:

### Option A: Docker (Recommended)
- Docker 20.10+ ([Install Docker](https://docs.docker.com/get-docker/))
- Docker Compose 2.0+ (included with Docker Desktop)
- 4GB RAM minimum, 8GB recommended

### Option B: Manual Setup
- Python 3.11+ ([Download](https://www.python.org/downloads/))
- Node.js 20+ ([Download](https://nodejs.org/))
- PostgreSQL 15+ with pgvector extension ([Install pgvector](https://github.com/pgvector/pgvector))
- Redis 7+ ([Install Redis](https://redis.io/download))
- 4GB RAM minimum

---

## Quick Start (Docker)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/railguardql.git
cd railguardql
```

### 2. Configure Environment Variables

```bash
# Backend configuration
cp backend/.env.example backend/.env

# Frontend configuration
cp frontend/.env.example frontend/.env
```

**Edit `backend/.env`** and update these critical settings:

```bash
# Required: Change in production
SECRET_KEY=your-secure-random-32-char-string-here

# Optional: Text2SQL API (use placeholder for now)
TEXT2SQL_API_URL=https://api.placeholder-text2sql.com/v1
TEXT2SQL_API_KEY=your-text2sql-api-key

# Optional: nl_cache_framework integration
NL_CACHE_API_URL=https://your-nl-cache-instance.com/v1
NL_CACHE_API_KEY=your-nl-cache-api-key
```

**Edit `frontend/.env`** (usually defaults are fine):

```bash
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Start All Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Celery Worker
- Frontend (port 3000)

### 4. Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Seed sample data (optional)
docker-compose exec backend python scripts/seed_data.py
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 6. Create First User

**Option A: Via API**

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "name": "Admin User",
    "password": "SecurePass123!"
  }'
```

**Option B: Via Frontend**

1. Navigate to http://localhost:3000
2. Click "Sign Up"
3. Fill in email, name, password
4. Login with credentials

### 7. View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Celery worker
docker-compose logs -f celery-worker
```

### 8. Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

---

## Manual Setup

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/railguardql.git
cd railguardql
```

### 2. Set Up PostgreSQL

```bash
# Install PostgreSQL 15+ and pgvector extension
# See: https://github.com/pgvector/pgvector#installation

# Create database
psql -U postgres -c "CREATE DATABASE railguardql;"
psql -U postgres -d railguardql -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 3. Set Up Redis

```bash
# macOS
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# Windows
# Download from https://redis.io/download
```

### 4. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
alembic upgrade head

# Seed sample data
python scripts/seed_data.py

# Start API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**In a new terminal**, start Celery worker:

```bash
cd backend
source venv/bin/activate
celery -A app.tasks.celery_app worker -l info
```

### 5. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env if needed

# Start development server
npm run dev
```

### 6. Access Application

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Configuration Guide

### Backend Environment Variables

Key variables in `backend/.env`:

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/railguardql

# Redis
REDIS_URL=redis://localhost:6379/0

# Security (CHANGE IN PRODUCTION)
SECRET_KEY=generate-with-openssl-rand-hex-32
JWT_EXPIRE_MINUTES=60

# Text2SQL API Integration
TEXT2SQL_API_URL=https://api.your-provider.com/v1
TEXT2SQL_API_KEY=your-key-here

# nl_cache_framework Integration
NL_CACHE_API_URL=https://your-instance.com/v1
NL_CACHE_API_KEY=your-cache-key

# AI/ML
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=cpu  # or 'cuda' if GPU available

# SQL Execution Limits
SQL_EXEC_TIMEOUT_SECONDS=30
SQL_EXEC_MAX_ROWS=1000
```

### Frontend Environment Variables

Key variables in `frontend/.env`:

```bash
# Backend API
VITE_API_BASE_URL=http://localhost:8000

# Features
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_LLM_JUDGE=false
```

---

## First Poll Walkthrough

### 1. Create a Catalog

1. Login to http://localhost:3000
2. Navigate to **Catalogs** → **Add Catalog**
3. Fill in:
   - **Name**: "E-Commerce Demo"
   - **Dialect**: PostgreSQL
   - **Schema**: Upload JSON or paste:

```json
{
  "tables": [
    {
      "name": "orders",
      "columns": [
        {"name": "id", "type": "INTEGER", "primary_key": true},
        {"name": "customer_id", "type": "INTEGER", "foreign_key": {"table": "customers", "column": "id"}},
        {"name": "total", "type": "DECIMAL(10,2)"},
        {"name": "is_test", "type": "BOOLEAN", "default": "false"},
        {"name": "created_at", "type": "TIMESTAMP"}
      ]
    },
    {
      "name": "customers",
      "columns": [
        {"name": "id", "type": "INTEGER", "primary_key": true},
        {"name": "name", "type": "VARCHAR(255)"},
        {"name": "email", "type": "VARCHAR(255)"}
      ]
    },
    {
      "name": "regions",
      "columns": [
        {"name": "id", "type": "INTEGER", "primary_key": true},
        {"name": "name", "type": "VARCHAR(100)"}
      ]
    }
  ]
}
```

4. Click **Save**

### 2. Generate Your First Poll

1. Navigate to **Home** → **New Poll**
2. Select catalog: "E-Commerce Demo"
3. Enter question: **"What was total revenue by region for last quarter?"**
4. Click **Generate**

**Expected Result**: 3 SQL candidates appear with scores and diagnostics.

### 3. Review Candidates

Each candidate card shows:
- **SQL Text**: Syntax-highlighted query
- **Score Breakdown**: Execution, schema validity, rule adherence, etc.
- **Result Preview**: First 10 rows
- **Diagnostics**: Tables used, joins, rules applied

**Winner badge** appears on highest-scoring candidate.

### 4. Submit Feedback

1. Select best candidate (or edit SQL if needed)
2. Add comment: *"Candidate 1 correctly filters test data"*
3. Click **Submit Feedback**
4. **Rule Suggestions Drawer** opens

### 5. Review Rule Suggestions

Example suggestions:

```dsl
TIME_GRAIN keyword "quarter" -> DATE_TRUNC('quarter', {date_col});
DEFAULT_FILTER when table == "orders" -> column "is_test" = false;
```

For each suggestion:
- Review **DSL text** (editable)
- Read **rationale**
- Check **coverage** (fixes X failures, Y regressions)
- Choose action: **Publish**, **Draft**, or **Reject**

### 6. Apply Rules & Rerun

1. Click **Apply & Rerun**
2. System runs **regression tests** (15 similar questions)
3. If all pass, new poll generated with updated rules
4. **Stability meter** shows convergence progress

### 7. Save to Cache (when stable)

Once stable (winner unchanged for 2+ runs):
1. Click **Save to Cache** on winner card
2. SQL saved to nl_cache_framework for future retrieval

---

## Troubleshooting

### Issue: Database Connection Failed

**Solution**:
```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT 1;"

# Verify pgvector extension
psql -U postgres -d railguardql -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Check DATABASE_URL in .env
echo $DATABASE_URL
```

### Issue: Celery Worker Not Starting

**Solution**:
```bash
# Check Redis is running
redis-cli ping  # Should return "PONG"

# Verify REDIS_URL in .env
echo $REDIS_URL

# Check Celery logs
docker-compose logs celery-worker
```

### Issue: Frontend Can't Connect to Backend

**Solution**:
```bash
# Verify backend is running
curl http://localhost:8000/health

# Check VITE_API_BASE_URL in frontend/.env
cat frontend/.env | grep VITE_API_BASE_URL

# Check CORS settings in backend/.env
cat backend/.env | grep CORS_ORIGINS
```

### Issue: Text2SQL API Errors

**Solution**:
```bash
# Using placeholder API? No real SQL will be generated
# To use real Text2SQL:
# 1. Get API key from your provider (OpenAI, Anthropic, etc.)
# 2. Update TEXT2SQL_API_URL and TEXT2SQL_API_KEY in backend/.env
# 3. Restart backend: docker-compose restart backend
```

### Issue: Import Errors After Dependencies Change

**Solution**:
```bash
# Backend
cd backend
pip install -r requirements.txt --upgrade

# Frontend
cd frontend
npm install
```

---

## Development Tips

### Hot Reload

Both frontend and backend support hot reload:
- **Backend**: Changes to `.py` files auto-reload FastAPI
- **Frontend**: Changes to `.tsx` files auto-refresh browser

### Database Reset

```bash
# Docker
docker-compose down -v
docker-compose up -d
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/seed_data.py

# Manual
psql -U postgres -c "DROP DATABASE railguardql;"
psql -U postgres -c "CREATE DATABASE railguardql;"
cd backend && alembic upgrade head
python scripts/seed_data.py
```

### View Database

```bash
# Docker
docker-compose exec postgres psql -U railguard -d railguardql

# Manual
psql -U postgres -d railguardql

# Common queries
\dt  # List tables
SELECT * FROM poll_round LIMIT 5;
SELECT * FROM rule_definition;
```

### API Testing with curl

```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"SecurePass123!"}' \
  | jq -r '.access_token')

# Generate poll
curl -X POST http://localhost:8000/api/v1/chainpoll/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"catalog_id":"<uuid>","question":"What was revenue last month?"}'
```

---

## Next Steps

1. **Read Documentation**:
   - [REQUIREMENTS.md](REQUIREMENTS.md): Full feature specification
   - [API_SPECIFICATION.md](API_SPECIFICATION.md): Complete API reference
   - [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md): Codebase layout

2. **Configure Integrations**:
   - Set up real Text2SQL API provider
   - Connect to nl_cache_framework instance

3. **Create Catalogs**:
   - Add your actual database schemas
   - Test with real queries

4. **Develop Rules**:
   - Create manual rules for your domain
   - Iterate with polls to refine

5. **Explore Analytics**:
   - View poll success rates
   - Track rule effectiveness
   - Identify failing query patterns

---

## Getting Help

- **Documentation**: Check `docs/` directory
- **Issues**: [GitHub Issues](https://github.com/yourusername/railguardql/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/railguardql/discussions)

---

Happy querying! 🚀
