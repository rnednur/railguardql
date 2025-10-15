# RailGuardQL - API Specification

**Version**: 1.0
**Base URL**: `/api/v1`
**Authentication**: JWT Bearer Token

---

## Table of Contents

1. [Authentication](#1-authentication)
2. [ChainPoll Endpoints](#2-chainpoll-endpoints)
3. [Rule Management](#3-rule-management)
4. [Catalog Management](#4-catalog-management)
5. [Analytics](#5-analytics)
6. [User Management](#6-user-management)
7. [External API Interfaces](#7-external-api-interfaces)

---

## 1. Authentication

### 1.1 Register User

**POST** `/auth/register`

Create a new user account.

**Request Body**:
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "SecurePass123!"
}
```

**Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "contributor",
  "is_active": true,
  "created_at": "2025-10-12T10:30:00Z"
}
```

**Error Responses**:
- `400`: Email already exists
- `422`: Validation error (weak password, invalid email)

---

### 1.2 Login

**POST** `/auth/login`

Authenticate and receive JWT tokens.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Error Responses**:
- `401`: Invalid credentials
- `403`: Account disabled

---

### 1.3 Refresh Token

**POST** `/auth/refresh`

Get new access token using refresh token.

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

### 1.4 Logout

**POST** `/auth/logout`

Invalidate refresh token.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (204 No Content)

---

## 2. ChainPoll Endpoints

### 2.1 Generate SQL (3-Candidate Poll)

**POST** `/chainpoll/generate`

Generate 3 SQL candidates using diverse context strategies.

**Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "question": "What was total revenue by region for last quarter?",
  "n_candidates": 3,
  "diversity_config": {
    "strategies": ["schema_first", "example_first", "rule_first"],
    "retrieval": {
      "top_k": [3, 5, 2],
      "recency_weight": [0.3, 0.5, 0.2],
      "min_similarity": 0.7
    },
    "decoding": {
      "temperatures": [0.2, 0.4, 0.2],
      "seeds": [42, 43, 44],
      "max_tokens": 500
    }
  },
  "use_rules": true,
  "use_cache": true,
  "enable_judge": false
}
```

**Response** (200 OK):
```json
{
  "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "question": "What was total revenue by region for last quarter?",
  "status": "scored",
  "candidates": [
    {
      "id": "c1-123e4567-e89b-12d3-a456-426614174000",
      "sql": "SELECT r.name AS region, SUM(o.total) AS revenue\nFROM orders o\nJOIN regions r ON o.region_id = r.id\nWHERE o.created_at >= DATE_TRUNC('quarter', CURRENT_DATE - INTERVAL '1 quarter')\n  AND o.is_test = false\nGROUP BY r.name\nORDER BY revenue DESC;",
      "context_strategy": "schema_first",
      "diagnostics": {
        "tables": ["orders", "regions"],
        "join_path": [
          {
            "from": "orders",
            "to": "regions",
            "condition": "orders.region_id = regions.id"
          }
        ],
        "rules_fired": [
          {
            "id": "rule-42",
            "type": "default_filter",
            "description": "Exclude test orders",
            "passed": true
          },
          {
            "id": "rule-53",
            "type": "synonym",
            "description": "Map 'revenue' to orders.total",
            "passed": true
          }
        ],
        "checks_passed": [
          "schema_valid",
          "exec_success",
          "non_empty",
          "syntax_valid"
        ],
        "checks_failed": [],
        "errors": []
      },
      "scores": {
        "exec_success": 1.0,
        "non_empty": 1.0,
        "rule_adherence": 1.0,
        "schema_validity": 1.0,
        "consistency": 0.67,
        "example_affinity": 0.85,
        "plau_score": 0.9,
        "judge_rank": null,
        "total": 6.42
      },
      "result_preview": [
        {"region": "West", "revenue": 450000.00},
        {"region": "East", "revenue": 380000.00},
        {"region": "North", "revenue": 320000.00}
      ]
    },
    {
      "id": "c2-223e4567-e89b-12d3-a456-426614174001",
      "sql": "SELECT regions.name, SUM(orders.total)\nFROM orders\nJOIN regions ON orders.region_id = regions.id\nWHERE orders.created_at >= '2024-07-01'\nGROUP BY regions.name;",
      "context_strategy": "example_first",
      "diagnostics": {
        "tables": ["orders", "regions"],
        "join_path": [
          {
            "from": "orders",
            "to": "regions",
            "condition": "orders.region_id = regions.id"
          }
        ],
        "rules_fired": [
          {
            "id": "rule-42",
            "type": "default_filter",
            "description": "Exclude test orders",
            "passed": false
          }
        ],
        "checks_passed": ["schema_valid", "exec_success", "non_empty"],
        "checks_failed": ["missing_test_filter"],
        "errors": []
      },
      "scores": {
        "exec_success": 1.0,
        "non_empty": 1.0,
        "rule_adherence": 0.75,
        "schema_validity": 1.0,
        "consistency": 0.67,
        "example_affinity": 0.9,
        "plau_score": 0.8,
        "judge_rank": null,
        "total": 6.12
      },
      "result_preview": [
        {"name": "West", "sum": 480000.00},
        {"name": "East", "sum": 390000.00}
      ]
    },
    {
      "id": "c3-323e4567-e89b-12d3-a456-426614174002",
      "sql": "SELECT region_name, order_total FROM sales_summary WHERE quarter = 'Q3';",
      "context_strategy": "rule_first",
      "diagnostics": {
        "tables": ["sales_summary"],
        "join_path": [],
        "rules_fired": [],
        "checks_passed": [],
        "checks_failed": ["schema_invalid_table"],
        "errors": ["Table 'sales_summary' does not exist"]
      },
      "scores": {
        "exec_success": 0.0,
        "non_empty": 0.0,
        "rule_adherence": 0.5,
        "schema_validity": 0.0,
        "consistency": 0.0,
        "example_affinity": 0.3,
        "plau_score": 0.4,
        "judge_rank": null,
        "total": 1.2
      },
      "result_preview": []
    }
  ],
  "winner_id": "c1-123e4567-e89b-12d3-a456-426614174000",
  "winner_explanation": [
    "Executed successfully and returned non-empty results",
    "Passed all 2 rule checks (default filter, synonym mapping)",
    "High example affinity (0.85) with approved cache entries",
    "Correct quarter calculation using DATE_TRUNC"
  ],
  "created_at": "2025-10-12T10:35:00Z",
  "created_by": "550e8400-e29b-41d4-a716-446655440000",
  "playbook_version": 3,
  "ruleset_version": 12
}
```

**Error Responses**:
- `400`: Invalid catalog_id or malformed request
- `404`: Catalog not found
- `500`: Text2SQL API error or generation failure
- `503`: Text2SQL service unavailable

---

### 2.2 Submit Feedback

**POST** `/chainpoll/{poll_id}/feedback`

Submit user selection and get rule suggestions.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "user_selected_candidate_id": "c1-123e4567-e89b-12d3-a456-426614174000",
  "user_comment": "C1 correctly filters test data and uses proper date functions",
  "edited_sql": null,
  "propose_rules": true
}
```

**Response** (200 OK):
```json
{
  "decision_id": "d-650e8400-e29b-41d4-a716-446655440000",
  "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
  "winner_candidate_id": "c1-123e4567-e89b-12d3-a456-426614174000",
  "user_selected_candidate_id": "c1-123e4567-e89b-12d3-a456-426614174000",
  "agrees_with_auto": true,
  "rule_suggestions": [
    {
      "id": "rs-750e8400-e29b-41d4-a716-446655440000",
      "rule_type": "time_grain",
      "dsl_text": "TIME_GRAIN keyword \"quarter\" -> DATE_TRUNC('quarter', {date_col});",
      "rationale": "Winner used DATE_TRUNC('quarter', ...) for 'last quarter'; loser used hardcoded date '2024-07-01'. This pattern appears in 8/12 similar questions.",
      "coverage_estimate": {
        "fixes_past_failures": 8,
        "at_risk_regressions": 0,
        "confidence": 1.0,
        "similar_questions": [
          "What was revenue in Q2?",
          "Show quarterly sales trends"
        ]
      }
    },
    {
      "id": "rs-850e8400-e29b-41d4-a716-446655440001",
      "rule_type": "agg_hint",
      "dsl_text": "AGG_HINT metric \"revenue\" -> SUM(orders.total) unit USD;",
      "rationale": "Winner used SUM(o.total) for 'revenue'; consistent across all candidates. Codify as canonical aggregation.",
      "coverage_estimate": {
        "fixes_past_failures": 3,
        "at_risk_regressions": 0,
        "confidence": 0.85
      }
    }
  ],
  "created_at": "2025-10-12T10:40:00Z"
}
```

**Error Responses**:
- `404`: Poll not found
- `400`: Invalid candidate_id
- `409`: Feedback already submitted for this poll

---

### 2.3 Apply Rules and Rerun

**POST** `/chainpoll/rules/apply`

Apply approved rules and trigger new poll generation for stability check.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `approver` or `admin`

**Request Body**:
```json
{
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
  "rule_suggestions": [
    {
      "suggestion_id": "rs-750e8400-e29b-41d4-a716-446655440000",
      "action": "accept_publish",
      "priority": 85
    },
    {
      "suggestion_id": "rs-850e8400-e29b-41d4-a716-446655440001",
      "action": "accept_draft"
    }
  ],
  "run_regression": true
}
```

**Response** (200 OK):
```json
{
  "new_ruleset_version": 13,
  "rules_applied": [
    {
      "rule_id": "rule-67",
      "suggestion_id": "rs-750e8400-e29b-41d4-a716-446655440000",
      "status": "published",
      "priority": 85
    },
    {
      "rule_id": "rule-68",
      "suggestion_id": "rs-850e8400-e29b-41d4-a716-446655440001",
      "status": "draft",
      "priority": 70
    }
  ],
  "regression_results": {
    "tests_run": 15,
    "passed": 14,
    "failed": 1,
    "duration_seconds": 28.3,
    "details": [
      {
        "question": "What was revenue in Q2?",
        "old_sql": "SELECT SUM(total) FROM orders WHERE created_at >= '2024-04-01' AND created_at < '2024-07-01';",
        "new_sql": "SELECT SUM(total) FROM orders WHERE created_at >= DATE_TRUNC('quarter', DATE '2024-04-01') AND created_at < DATE_TRUNC('quarter', DATE '2024-07-01');",
        "status": "pass",
        "improvement": "Consistent date handling"
      },
      {
        "question": "Show me last month's orders",
        "old_sql": "SELECT * FROM orders WHERE created_at >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '1 month');",
        "new_sql": "SELECT * FROM orders WHERE created_at >= DATE_TRUNC('quarter', CURRENT_DATE - INTERVAL '1 month');",
        "status": "fail",
        "reason": "TIME_GRAIN rule incorrectly applied 'quarter' to 'month' keyword"
      }
    ]
  },
  "rerun_poll": {
    "poll_id": "p-660e8400-e29b-41d4-a716-446655440000",
    "question": "What was total revenue by region for last quarter?",
    "status": "scored",
    "candidates": [...],
    "winner_id": "c1-...",
    "stability_check": {
      "rerun_count": 1,
      "stable": false,
      "winner_unchanged": true,
      "score_variance": 0.05,
      "criteria_met": {
        "min_reruns": false,
        "winner_unchanged_runs": 1,
        "score_variance_threshold": true,
        "exec_success": true,
        "rule_adherence": true
      }
    }
  }
}
```

**Error Responses**:
- `403`: Insufficient permissions (requires approver role)
- `404`: Poll or suggestions not found
- `400`: Regression failures block publish (if action=accept_publish)

---

### 2.4 Get Poll Details

**GET** `/chainpoll/{poll_id}`

Retrieve full audit trail for a poll.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "question": "What was total revenue by region for last quarter?",
  "status": "decided",
  "candidates": [...],
  "decision": {
    "id": "d-650e8400-e29b-41d4-a716-446655440000",
    "winner_candidate_id": "c1-...",
    "user_selected_candidate_id": "c1-...",
    "user_comment": "C1 correctly filters test data...",
    "created_by": "550e8400-e29b-41d4-a716-446655440000",
    "created_at": "2025-10-12T10:40:00Z"
  },
  "rule_suggestions": [...],
  "stability_checks": [
    {
      "id": "sc-760e8400-e29b-41d4-a716-446655440000",
      "rerun_count": 2,
      "stable": true,
      "created_at": "2025-10-12T10:45:00Z"
    }
  ],
  "playbook_version": 3,
  "ruleset_version": 12,
  "created_at": "2025-10-12T10:35:00Z",
  "created_by": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

### 2.5 Get Question History

**GET** `/chainpoll/question/{question_hash}/history`

Get all poll rounds for the same/similar question.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `limit` (int, default=10): Max number of polls
- `offset` (int, default=0): Pagination offset

**Response** (200 OK):
```json
{
  "question_hash": "sha256:a3b5c7d9...",
  "original_question": "What was total revenue by region for last quarter?",
  "total_count": 5,
  "polls": [
    {
      "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
      "winner_sql": "SELECT r.name, SUM(o.total) ...",
      "winner_score": 6.42,
      "ruleset_version": 12,
      "status": "stable",
      "created_at": "2025-10-12T10:35:00Z"
    },
    {
      "poll_id": "p-450e8400-e29b-41d4-a716-446655440000",
      "winner_sql": "SELECT region, SUM(amount) ...",
      "winner_score": 5.8,
      "ruleset_version": 10,
      "status": "decided",
      "created_at": "2025-10-10T14:20:00Z",
      "diff": {
        "sql_changed": true,
        "score_improved": 0.62,
        "new_rules_applied": ["rule-67", "rule-68"]
      }
    }
  ]
}
```

---

### 2.6 Get Stability Status

**GET** `/chainpoll/{poll_id}/stability`

Get real-time stability check status.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
  "stable": true,
  "rerun_count": 3,
  "max_reruns": 5,
  "metrics": {
    "winner_unchanged": true,
    "winner_unchanged_runs": 3,
    "score_variance": 0.04,
    "score_variance_threshold": 0.08,
    "exec_success": 1.0,
    "rule_adherence": 0.98
  },
  "criteria_met": {
    "min_reruns": true,
    "winner_unchanged_runs": true,
    "score_variance_threshold": true,
    "exec_success": true,
    "rule_adherence": true
  },
  "last_checked_at": "2025-10-12T10:50:00Z"
}
```

---

## 3. Rule Management

### 3.1 List Rules

**GET** `/rules`

Get paginated list of rules.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `catalog_id` (uuid, optional): Filter by catalog
- `rule_type` (enum, optional): Filter by type (synonym, join_hint, agg_hint, default_filter, disallow, time_grain)
- `status` (enum, optional): Filter by status (draft, published, archived)
- `search` (string, optional): Search in DSL text and description
- `page` (int, default=1)
- `limit` (int, default=20, max=100)

**Response** (200 OK):
```json
{
  "total": 47,
  "page": 1,
  "limit": 20,
  "rules": [
    {
      "id": "rule-42",
      "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "rule_type": "default_filter",
      "dsl_text": "DEFAULT_FILTER when table == \"orders\" -> column \"is_test\" = false;",
      "priority": 100,
      "status": "published",
      "description": "Exclude test orders from all queries",
      "version": 1,
      "applications_count": 234,
      "fixes_count": 12,
      "last_applied_at": "2025-10-12T09:30:00Z",
      "created_at": "2025-09-01T10:00:00Z",
      "created_by": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "John Doe"
      },
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

### 3.2 Get Rule Details

**GET** `/rules/{rule_id}`

Get detailed rule information.

**Response** (200 OK):
```json
{
  "id": "rule-42",
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "rule_type": "default_filter",
  "dsl_text": "DEFAULT_FILTER when table == \"orders\" -> column \"is_test\" = false;",
  "priority": 100,
  "status": "published",
  "description": "Exclude test orders from all queries",
  "version": 1,
  "usage_stats": {
    "applications_count": 234,
    "fixes_count": 12,
    "regression_count": 0,
    "avg_score_improvement": 0.15,
    "last_applied_at": "2025-10-12T09:30:00Z"
  },
  "version_history": [
    {
      "version": 1,
      "dsl_text": "DEFAULT_FILTER when table == \"orders\" -> column \"is_test\" = false;",
      "changed_at": "2025-09-01T10:00:00Z",
      "changed_by": "John Doe"
    }
  ],
  "created_at": "2025-09-01T10:00:00Z",
  "created_by": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe",
    "email": "john@example.com"
  },
  "updated_at": "2025-09-01T10:00:00Z"
}
```

---

### 3.3 Create Rule

**POST** `/rules`

Create a new rule manually.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `contributor`, `approver`, or `admin`

**Request Body**:
```json
{
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "rule_type": "synonym",
  "dsl_text": "SYNONYM \"customer_count\" -> column customers.id agg COUNT(DISTINCT);",
  "priority": 85,
  "status": "draft",
  "description": "Standardize customer counting with DISTINCT"
}
```

**Response** (201 Created):
```json
{
  "id": "rule-99",
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "rule_type": "synonym",
  "dsl_text": "SYNONYM \"customer_count\" -> column customers.id agg COUNT(DISTINCT);",
  "priority": 85,
  "status": "draft",
  "description": "Standardize customer counting with DISTINCT",
  "version": 1,
  "validation": {
    "valid": true,
    "errors": [],
    "warnings": []
  },
  "created_at": "2025-10-12T11:00:00Z",
  "created_by": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "John Doe"
  }
}
```

**Error Responses**:
- `400`: Invalid DSL syntax or schema references
- `409`: Conflicts with existing rule

---

### 3.4 Update Rule

**PUT** `/rules/{rule_id}`

Update existing rule.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `approver` or `admin` (for publishing)

**Request Body**:
```json
{
  "dsl_text": "SYNONYM \"customer_count\" -> column customers.id agg COUNT(DISTINCT);",
  "priority": 90,
  "description": "Updated description",
  "status": "published"
}
```

**Response** (200 OK): Same as Create Rule response with incremented version

---

### 3.5 Delete Rule

**DELETE** `/rules/{rule_id}`

Archive a rule (soft delete).

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `approver` or `admin`

**Response** (204 No Content)

---

### 3.6 Publish Rule

**POST** `/rules/{rule_id}/publish`

Publish a draft rule (runs regression tests first).

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `approver` or `admin`

**Request Body**:
```json
{
  "run_regression": true,
  "regression_sample_size": 15
}
```

**Response** (200 OK):
```json
{
  "rule_id": "rule-99",
  "status": "published",
  "ruleset_version": 14,
  "regression_results": {
    "tests_run": 15,
    "passed": 15,
    "failed": 0
  },
  "published_at": "2025-10-12T11:05:00Z"
}
```

**Error Responses**:
- `400`: Regression failures (rule remains draft)
- `409`: Rule conflicts detected

---

### 3.7 Get Rule Usage Stats

**GET** `/rules/{rule_id}/usage`

Get detailed usage statistics for a rule.

**Response** (200 OK):
```json
{
  "rule_id": "rule-42",
  "applications_count": 234,
  "fixes_count": 12,
  "regression_count": 0,
  "avg_score_improvement": 0.15,
  "application_timeline": [
    {
      "date": "2025-10-12",
      "applications": 12,
      "fixes": 2
    }
  ],
  "top_questions": [
    {
      "question": "What was revenue last quarter?",
      "applications": 8,
      "avg_score_improvement": 0.25
    }
  ]
}
```

---

## 4. Catalog Management

### 4.1 List Catalogs

**GET** `/catalogs`

Get all schema catalogs.

**Response** (200 OK):
```json
{
  "catalogs": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "name": "E-Commerce Production",
      "description": "Production database for e-commerce platform",
      "dialect": "postgresql",
      "table_count": 24,
      "rule_count": 47,
      "created_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

### 4.2 Get Catalog Details

**GET** `/catalogs/{catalog_id}`

Get detailed catalog information including schema.

**Response** (200 OK):
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "name": "E-Commerce Production",
  "description": "Production database for e-commerce platform",
  "dialect": "postgresql",
  "schema": {
    "tables": [
      {
        "name": "orders",
        "row_count": 1250000,
        "columns": [
          {
            "name": "id",
            "type": "INTEGER",
            "nullable": false,
            "primary_key": true
          },
          {
            "name": "customer_id",
            "type": "INTEGER",
            "nullable": false,
            "foreign_key": {
              "table": "customers",
              "column": "id"
            }
          },
          {
            "name": "total",
            "type": "DECIMAL(10,2)",
            "nullable": false
          },
          {
            "name": "is_test",
            "type": "BOOLEAN",
            "nullable": false,
            "default": "false"
          }
        ]
      }
    ],
    "relationships": [
      {
        "from_table": "orders",
        "from_column": "customer_id",
        "to_table": "customers",
        "to_column": "id",
        "relationship_type": "many_to_one"
      }
    ]
  },
  "connection_status": "connected",
  "last_introspected_at": "2025-10-12T08:00:00Z",
  "created_at": "2025-09-01T10:00:00Z"
}
```

---

### 4.3 Create Catalog

**POST** `/catalogs`

Create new schema catalog.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `admin`

**Request Body**:
```json
{
  "name": "Analytics Warehouse",
  "description": "Snowflake analytics database",
  "dialect": "snowflake",
  "connection_string": "snowflake://user:pass@account.snowflakecomputing.com/database",
  "schema_json": {
    "tables": [...]
  }
}
```

**Response** (201 Created): Same structure as Get Catalog Details

---

### 4.4 Introspect Schema

**POST** `/catalogs/{catalog_id}/introspect`

Auto-fetch schema from database connection.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Required Role**: `admin`

**Response** (200 OK):
```json
{
  "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "tables_discovered": 24,
  "columns_discovered": 187,
  "relationships_discovered": 35,
  "introspected_at": "2025-10-12T11:30:00Z"
}
```

---

### 4.5 Test Connection

**POST** `/catalogs/{catalog_id}/test-connection`

Validate database connection.

**Response** (200 OK):
```json
{
  "status": "success",
  "connection_time_ms": 45,
  "read_only": true,
  "dialect_version": "PostgreSQL 15.3"
}
```

**Error Responses**:
- `400`: Connection failed (includes error message)

---

## 5. Analytics

### 5.1 Poll Analytics

**GET** `/analytics/polls`

Get poll success metrics.

**Query Parameters**:
- `start_date` (date, optional): Filter from date
- `end_date` (date, optional): Filter to date
- `catalog_id` (uuid, optional): Filter by catalog

**Response** (200 OK):
```json
{
  "date_range": {
    "start": "2025-10-01",
    "end": "2025-10-12"
  },
  "total_polls": 342,
  "stable_polls": 287,
  "stability_rate": 0.839,
  "avg_reruns_to_stability": 2.3,
  "avg_generation_time_seconds": 8.2,
  "strategy_performance": [
    {
      "strategy": "schema_first",
      "win_count": 145,
      "win_rate": 0.424,
      "avg_score": 6.1
    },
    {
      "strategy": "example_first",
      "win_count": 120,
      "win_rate": 0.351,
      "avg_score": 5.9
    },
    {
      "strategy": "rule_first",
      "win_count": 77,
      "win_rate": 0.225,
      "avg_score": 5.5
    }
  ],
  "timeline": [
    {
      "date": "2025-10-12",
      "polls": 28,
      "stable": 24,
      "avg_reruns": 2.1
    }
  ]
}
```

---

### 5.2 Rule Analytics

**GET** `/analytics/rules`

Get rule effectiveness metrics.

**Response** (200 OK):
```json
{
  "total_rules": 47,
  "published_rules": 38,
  "draft_rules": 9,
  "top_rules": [
    {
      "rule_id": "rule-42",
      "rule_type": "default_filter",
      "applications_count": 234,
      "fixes_count": 12,
      "avg_score_improvement": 0.15
    }
  ],
  "rule_type_distribution": [
    {"rule_type": "default_filter", "count": 12},
    {"rule_type": "synonym", "count": 15},
    {"rule_type": "join_hint", "count": 8}
  ],
  "application_timeline": [...]
}
```

---

### 5.3 Query Pattern Analytics

**GET** `/analytics/queries`

Get common query patterns and failures.

**Response** (200 OK):
```json
{
  "top_failing_questions": [
    {
      "question": "Show me customer lifetime value",
      "failure_count": 12,
      "last_failure": "2025-10-11T15:30:00Z",
      "common_errors": ["Table 'ltv_summary' does not exist"]
    }
  ],
  "common_patterns": [
    {
      "pattern": "revenue_by_dimension",
      "count": 89,
      "success_rate": 0.92,
      "example": "What was revenue by region last quarter?"
    }
  ]
}
```

---

## 6. User Management

### 6.1 Get Current User

**GET** `/users/me`

Get authenticated user profile.

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "contributor",
  "is_active": true,
  "created_at": "2025-09-15T10:00:00Z",
  "preferences": {
    "theme": "dark",
    "default_catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  }
}
```

---

### 6.2 Update User Profile

**PUT** `/users/me`

Update current user profile.

**Request Body**:
```json
{
  "name": "John Smith",
  "preferences": {
    "theme": "light",
    "default_catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  }
}
```

**Response** (200 OK): Same as Get Current User

---

## 7. External API Interfaces

### 7.1 Placeholder Text2SQL API

**Base URL**: `https://api.placeholder-text2sql.com/v1`

This is a **placeholder API** specification. Replace with your actual Text2SQL provider.

#### Generate SQL

**POST** `/generate`

**Request**:
```json
{
  "query": "What was revenue last quarter?",
  "schema": {
    "tables": [
      {
        "name": "orders",
        "columns": ["id", "total", "created_at"]
      }
    ]
  },
  "examples": [
    {
      "nl_query": "What was revenue last month?",
      "sql": "SELECT SUM(total) FROM orders WHERE created_at >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '1 month');"
    }
  ],
  "rules": [
    {
      "type": "default_filter",
      "constraint": "Always exclude is_test = true"
    }
  ],
  "dialect": "postgresql",
  "temperature": 0.2,
  "seed": 42,
  "max_tokens": 500
}
```

**Response**:
```json
{
  "sql": "SELECT SUM(total) AS revenue FROM orders WHERE created_at >= DATE_TRUNC('quarter', CURRENT_DATE - INTERVAL '1 quarter') AND is_test = false;",
  "confidence": 0.87,
  "reasoning": "Applied quarter date truncation based on 'last quarter' keyword. Added default test filter."
}
```

---

### 7.2 nl_cache_framework API

**Base URL**: Configured in environment (`NL_CACHE_API_URL`)

#### Retrieve Similar Examples

**GET** `/v1/cache`

**Query Parameters**:
- `query`: NL query text (will be embedded)
- `top_k`: Number of results (default 10)
- `validation_status`: Filter by status (e.g., "approved")

**Response**:
```json
{
  "entries": [
    {
      "id": "cache-123",
      "nl_query": "What was revenue last month?",
      "template": "SELECT SUM(order_total) FROM sales WHERE created_at >= ...",
      "template_type": "SQL",
      "validation_status": "approved",
      "similarity_score": 0.92,
      "created_at": "2025-09-20T10:00:00Z"
    }
  ]
}
```

#### Save Approved SQL

**POST** `/v1/cache`

**Request**:
```json
{
  "nl_query": "What was total revenue by region for last quarter?",
  "template": "SELECT r.name, SUM(o.total) FROM orders o JOIN regions r ...",
  "template_type": "SQL",
  "validation_status": "approved",
  "metadata": {
    "poll_id": "p-550e8400-e29b-41d4-a716-446655440000",
    "rules_applied": ["rule-42", "rule-53"],
    "score": 6.42,
    "catalog_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  }
}
```

**Response** (201 Created):
```json
{
  "id": "cache-456",
  "nl_query": "What was total revenue by region for last quarter?",
  "template": "SELECT r.name, SUM(o.total) FROM orders o JOIN regions r ...",
  "validation_status": "approved",
  "created_at": "2025-10-12T11:00:00Z"
}
```

---

## Error Response Format

All error responses follow this structure:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Poll with id 'p-invalid' not found",
    "details": {
      "poll_id": "p-invalid"
    },
    "timestamp": "2025-10-12T11:00:00Z",
    "request_id": "req-550e8400-e29b-41d4-a716-446655440000"
  }
}
```

### Common Error Codes
- `AUTHENTICATION_REQUIRED`: Missing or invalid token
- `AUTHORIZATION_FAILED`: Insufficient permissions
- `RESOURCE_NOT_FOUND`: Requested resource doesn't exist
- `VALIDATION_ERROR`: Request body validation failed
- `CONFLICT`: Resource conflict (duplicate, constraint violation)
- `EXTERNAL_API_ERROR`: Text2SQL or nl_cache API error
- `INTERNAL_ERROR`: Unexpected server error

---

## Rate Limiting

**Default Limits**:
- 100 requests per minute per user
- 10 concurrent poll generations per user

**Headers** (included in all responses):
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 87
X-RateLimit-Reset: 1697115600
```

**429 Response** (Rate Limit Exceeded):
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded. Try again in 45 seconds.",
    "retry_after": 45
  }
}
```

---

## Pagination

All list endpoints support pagination:

**Query Parameters**:
- `page` (int, default=1)
- `limit` (int, default=20, max=100)

**Response Structure**:
```json
{
  "total": 342,
  "page": 1,
  "limit": 20,
  "pages": 18,
  "items": [...]
}
```

---

## Webhooks (Future Enhancement)

Planned webhook events:
- `poll.completed`: Poll reached stability
- `rule.published`: New rule published
- `regression.failed`: Regression test failures detected

---

## OpenAPI Documentation

Interactive API documentation available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

---

## Changelog

**v1.0** (2025-10-12):
- Initial API specification
- ChainPoll endpoints
- Rule management
- Catalog management
- Analytics endpoints
- External API interfaces (placeholder Text2SQL, nl_cache_framework)
