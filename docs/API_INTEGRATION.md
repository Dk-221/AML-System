# AML_System API Integration Specification

This document details the complete API integration contracts between the Next.js frontend and the FastAPI SQLite backend for the AML_System platform.

## Architecture Overview

- **Base URL**: `http://localhost:8001/api/v1`
- **Frontend URL**: `http://localhost:3001`
- **Default Database**: SQLite (`aml_system.db`)
- **Authentication**: JWT Bearer Token (`Authorization: Bearer <token>`)

---

## Data Models & TypeScript Contracts

### 1. Types & Enums
- **Severity**: `"Critical" | "High" | "Medium" | "Low"`
- **WorkStatus**: `"New" | "In review" | "Escalated" | "Resolved" | "Open" | "In progress" | "Closed"`
- **CustomerCategory**: `Severity | "Standard"`
- **CustomerStatus**: `"Active" | "Restricted" | "Under review"`
- **Roles**: `"Admin" | "AML Manager" | "AML Analyst" | "Viewer"`

---

## Endpoint Catalog

### 1. Authentication (`/api/v1/auth`)

#### `POST /auth/register`
- **Description**: Registers a new analyst or system user.
- **Request Body**:
  ```json
  {
    "email": "analyst@institution.com",
    "password": "Password123!",
    "full_name": "Maya Chen",
    "role": "AML Analyst"
  }
  ```
- **Response** (`201 Created`):
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "email": "analyst@institution.com",
      "full_name": "Maya Chen",
      "role": "AML Analyst"
    }
  }
  ```
- **DB Tables**: `users`, `roles`, `audit_logs`

#### `POST /auth/login`
- **Description**: Authenticates user and returns JWT token.
- **Request Body**: (Form-data or JSON):
  ```json
  {
    "username": "analyst@institution.com",
    "password": "Password123!"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "email": "analyst@institution.com",
      "full_name": "Maya Chen",
      "role": "AML Analyst"
    }
  }
  ```

#### `GET /auth/me`
- **Headers**: `Authorization: Bearer <token>`
- **Response** (`200 OK`):
  ```json
  {
    "id": 1,
    "email": "analyst@institution.com",
    "full_name": "Maya Chen",
    "role": "AML Analyst"
  }
  ```

---

### 2. Transactions (`/api/v1/transactions`)

Matches frontend `Transaction` interface:
```typescript
interface Transaction {
  id: string;
  sender: string;
  senderId: string;
  receiver: string;
  receiverId: string;
  amount: number;
  currency: string;
  type: string;
  country: string;
  risk: number;
  status: WorkStatus;
  time: string;
  rule: string;
}
```

#### `GET /transactions`
- **Query Parameters**:
  - `search`: string (filters across id, sender, receiver, country, type, rule)
  - `country`: string (e.g. "Hong Kong", "All countries")
  - `risk_level`: string ("Critical", "High", "Medium", "Low", "All risk levels")
  - `min_amount`: float
  - `max_amount`: float
  - `customer_id`: string (filters senderId or receiverId)
  - `sort_by`: string ("risk", "time", "amount")
  - `order`: string ("desc", "asc")
  - `page`: int (default 1)
  - `limit`: int (default 50)
- **Response** (`200 OK`):
  - Returns `Transaction[]` matching frontend expectations, with custom headers `X-Total-Count`, `X-Total-Pages` or JSON array format.

#### `GET /transactions/{id}`
- **Path Parameter**: `id` (e.g. `TXN-9042187`)
- **Response** (`200 OK`): `Transaction` object.

#### `POST /transactions`
- **Description**: Ingests a new single transaction, executes AML detection rules synchronously, generates risk score and conditional alert.
- **Request Body**:
  ```json
  {
    "sender": "Northstar Imports LLC",
    "senderId": "CUS-00814",
    "receiver": "Meridian Trade Group",
    "receiverId": "CUS-00418",
    "amount": 48250,
    "currency": "USD",
    "type": "International wire",
    "country": "Hong Kong"
  }
  ```
- **Response** (`201 Created`): `Transaction` object with computed `risk`, `rule`, `status`, and `id`.

#### `POST /transactions/import`
- **Description**: Imports transactions from CSV data (multipart/form-data `file` or JSON payload).
- **Response** (`200 OK`):
  ```json
  {
    "imported_count": 50,
    "failed_count": 0,
    "alerts_generated": 5,
    "errors": []
  }
  ```

---

### 3. Alerts (`/api/v1/alerts`)

Matches frontend `Alert` interface:
```typescript
interface Alert {
  id: string;
  transactionId: string;
  customer: string;
  rule: string;
  risk: number;
  severity: Severity;
  analyst: string;
  status: WorkStatus;
  time: string;
  rationale: string;
}
```

#### `GET /alerts`
- **Query Parameters**: `severity`, `status`, `analyst`, `search`
- **Response** (`200 OK`): `Alert[]`

#### `GET /alerts/{id}`
- **Response** (`200 OK`): `Alert` object.

#### `PATCH /alerts/{id}`
- **Request Body**:
  ```json
  {
    "analyst": "M. Chen",
    "status": "Escalated"
  }
  ```
- **Response** (`200 OK`): Updated `Alert` object.
- **Audit**: Automatically logs audit event in `audit_logs`.

#### `POST /alerts/{id}/notes`
- **Request Body**: `{"note": "Reviewed beneficiary documentation."}`
- **Response** (`200 OK`): `{"success": true, "note_id": 12}`

---

### 4. Customers (`/api/v1/customers`)

Matches frontend `Customer` interface:
```typescript
interface Customer {
  id: string;
  name: string;
  accountType: string;
  country: string;
  transactions: number;
  risk: number;
  category: Severity | "Standard";
  status: "Active" | "Restricted" | "Under review";
  alerts: number;
  joined: string;
}
```

#### `GET /customers`
- **Query Parameters**: `search`, `category`, `status`
- **Response** (`200 OK`): `Customer[]`

#### `GET /customers/{id}`
- **Response** (`200 OK`): `Customer` object with full risk profile details, account numbers, and history.

#### `POST /customers`
- **Request Body**:
  ```json
  {
    "name": "Acme Holdings Corp",
    "accountType": "Business · Corporate",
    "country": "United States",
    "status": "Active"
  }
  ```
- **Response** (`201 Created`): `Customer` object.

---

### 5. Detections & Monitoring (`/api/v1/detections` and `/api/v1/detection`)

Matches frontend `Detection` interface:
```typescript
interface Detection {
  name: string;
  description: string;
  conditions: string[];
  severity: Severity;
  score: number;
  transactionId: string;
  time: string;
  rationale: string;
}
```

#### `GET /detections` and `GET /detection/results`
- **Response** (`200 OK`): `Detection[]`

#### `GET /detection/rules`
- **Response** (`200 OK`): List of configured active monitoring rules with parameter thresholds.

#### `POST /detection/run` or `POST /monitoring/run`
- **Description**: Triggers monitoring cycle across transactions to flag anomalies.
- **Response** (`200 OK`): Summary of evaluated transactions and generated alerts.

---

### 6. Risk Engine (`/api/v1/risk`)

#### `GET /risk/distribution`
- **Response** (`200 OK`):
  ```json
  [
    { "label": "Low (0–29)", "value": 12840, "color": "#22d3ee" },
    { "label": "Medium (30–59)", "value": 9240, "color": "#3b82f6" },
    { "label": "High (60–79)", "value": 3621, "color": "#f59e0b" },
    { "label": "Critical (80+)", "value": 1842, "color": "#ef4444" }
  ]
  ```

#### `GET /risk/overview`
- **Response** (`200 OK`): Portfolio exposure metrics, weighted risk averages, pending reviews.

#### `GET /risk/customers/{customer_id}`
- **Response** (`200 OK`): Breakdown of activity score, geographic score, customer baseline deviations.

---

### 7. Cases & Investigations (`/api/v1/cases` and `/api/v1/investigations`)

Matches frontend `CaseRecord` interface:
```typescript
interface CaseRecord {
  id: string;
  title: string;
  priority: Severity;
  category: string;
  analyst: string;
  created: string;
  due: string;
  status: WorkStatus;
  customer: string;
  transaction: string;
}
```

#### `GET /cases` and `GET /investigations`
- **Response** (`200 OK`): `CaseRecord[]`

#### `POST /cases` and `POST /investigations`
- **Request Body**:
  ```json
  {
    "title": "Northstar Imports · Cross-border movement",
    "customer": "CUS-00814",
    "priority": "High",
    "analyst": "M. Chen",
    "category": "Analyst review",
    "note": "Initial investigation context"
  }
  ```
- **Response** (`201 Created`): `CaseRecord`

#### `PATCH /cases/{id}`
- **Request Body**: Partial update (`status`, `analyst`, `priority`, etc.)
- **Response** (`200 OK`): Updated `CaseRecord`

#### `POST /cases/{id}/notes`
- **Request Body**: `{"note": "Investigation observation findings"}`
- **Response** (`200 OK`): `{"id": 1, "case_id": "CAS-2026-00847", "note": "...", "created_at": "..."}`

#### `GET /cases/{id}/notes`
- **Response** (`200 OK`): List of notes for the case.

---

### 8. Sanctions Screening (`/api/v1/screening`)

#### `GET /screening`
- **Query Parameters**:
  - `query`: string (name or identifier)
  - `type`: string ("Individual", "Business", "Any type")
  - `country`: string ("Any country", "Hong Kong", etc.)
- **Response** (`200 OK`):
  ```json
  [
    {
      "name": "Northstar Trade Holdings",
      "kind": "Business",
      "country": "Hong Kong",
      "score": 92,
      "source": "Synthetic Watchlist A",
      "status": "Needs review",
      "customer": "Northstar Imports LLC"
    }
  ]
  ```

#### `POST /screening`
- **Request Body**:
  ```json
  {
    "name": "John Doe",
    "type": "Individual",
    "country": "United States"
  }
  ```
- **Response** (`200 OK`): Screening results with match candidates and similarity confidence.

---

### 9. Analytics (`/api/v1/analytics`)

#### `GET /analytics/overview`
- **Response** (`200 OK`):
  ```json
  {
    "total_transactions": 28642,
    "transactions_monitored": 28642,
    "suspicious_activity": 184,
    "active_alerts": 98,
    "open_investigations": 32,
    "high_risk_customers": 216
  }
  ```

#### `GET /analytics/volume`
- **Response** (`200 OK`): Array of `{ time: string, volume: number, flagged: number }`

#### `GET /analytics/severity`
- **Response** (`200 OK`): Array of `{ name: string, value: number, color: string }`

#### `GET /analytics/geography`
- **Response** (`200 OK`): Array of `{ country: string, code: string, volume: number, risk: string }`

---

### 10. Audit Logs (`/api/v1/audit-logs`)

Matches frontend `AuditEvent`:
```typescript
interface AuditEvent {
  analyst: string;
  action: string;
  resource: string;
  time: string;
  description: string;
}
```

#### `GET /audit-logs`
- **Query Parameters**: `search`, `action`
- **Response** (`200 OK`): `AuditEvent[]`

---

### 11. Reports (`/api/v1/reports`)

#### `GET /reports/summary`
- **Response** (`200 OK`): Operational metrics summary across monitoring, alerts, cases, and rules.

#### `GET /reports/export`
- **Query Parameters**: `type` ("transactions", "alerts", "customers", "cases")
- **Response** (`200 OK`): `text/csv` attachment.

---

### 12. AI Investigation Assistant (`/api/v1/investigations/assistant`)

#### `POST /investigations/assistant`
- **Request Body**:
  ```json
  {
    "prompt": "Summarize suspicious activity",
    "case_id": "CAS-2026-00847"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "response": "Activity shows a concentrated increase in outbound payments...",
    "disclaimer": "This is a deterministic AI-assisted analysis and not a regulatory determination."
  }
  ```
