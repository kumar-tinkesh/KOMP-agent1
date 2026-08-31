# System Architecture

## High-Level Overview

The Multi-Tenant IMAP Email Manager is a layered Python application with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interfaces                           │
│  ┌──────────────────┐           ┌─────────────────────────┐ │
│  │  CLI (climain.py)│           │  FastAPI REST API       │ │
│  │  - Admin Menu    │           │  - JSON Endpoints       │ │
│  │  - Client Menu   │           │  - Swagger UI           │ │
│  └──────────────────┘           └─────────────────────────┘ │
└────────────┬─────────────────────────────┬──────────────────┘
             │                             │
┌────────────┴─────────────────────────────┴──────────────────┐
│              Application Logic Layer                         │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────┐ │
│  │   Email Service  │  │  Client Service  │  │ LLM Layer │ │
│  │                  │  │                  │  │           │ │
│  │  - List emails   │  │  - User CRUD     │  │ - Gemini  │ │
│  │  - Download      │  │  - IMAP mgmt     │  │ - Base    │ │
│  │  - Extract       │  │  - Validation    │  │   Client  │ │
│  └──────────────────┘  └──────────────────┘  └───────────┘ │
└────────────┬─────────────────────────────┬──────────────────┘
             │                             │
┌────────────┴─────────────────────────────┴──────────────────┐
│              Security & Authentication                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  - PBKDF2 Password Hashing                           │   │
│  │  - Fernet Encryption (credentials)                   │   │
│  │  - Custom Token Management                           │   │
│  │  - Role-Based Access Control (Admin/Client)          │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────┬──────────────────────────────────────────────┬──┘
             │                                              │
┌────────────┴──────────────────┐    ┌────────────────────┴──┐
│     Data Access Layer          │    │   External Services   │
│  ┌──────────────────────────┐  │    │  ┌────────────────┐  │
│  │   SQLite Database        │  │    │  │ Gmail (IMAP)   │  │
│  │   - Users/Clients        │  │    │  │ - Email fetch  │  │
│  │   - Encrypted Creds      │  │    │  │ - Attachments  │  │
│  │   - Session Data         │  │    │  └────────────────┘  │
│  └──────────────────────────┘  │    │                       │
│                                 │    │  ┌────────────────┐  │
│                                 │    │  │ Google Gemini  │  │
│                                 │    │  │ - LLM Analysis │  │
│                                 │    │  └────────────────┘  │
└─────────────────────────────────┘    └────────────────────┘
```

---

## Component Breakdown

### 1. User Interfaces

#### CLI Interface (`src/climain.py`)
- **Entry Point**: `src/climain.py`
- **Menu System**:
  - Admin menu: user management, configuration
  - Client menu: email operations
- **Authentication**: Login with username/password
- **Interactive**: Menu-driven, text-based interface

**Structure**:
```
src/
├── climain.py          # Main CLI router
└── cli/
    ├── admin.py        # Admin CLI operations
    └── client.py       # Client CLI operations
```

#### REST API (`backend/`)
- **Entry Point**: `backend/main.py`
- **Framework**: FastAPI
- **Documentation**: Auto-generated Swagger UI at `/docs`
- **Routes**:
  - `auth/` — Login/logout
  - `admin/` — User management
  - `client/` — Email operations

**Structure**:
```
backend/
├── main.py             # FastAPI app initialization
├── dependencies.py     # Auth middleware, token validation
└── routers/
    ├── auth.py         # Authentication endpoints
    ├── admin.py        # Admin endpoints
    └── client.py       # Client email endpoints
```

---

### 2. Application Logic Layer

#### Email Service (`src/services/email_service.py`)
**Responsibilities**:
- Connect to IMAP server (Gmail)
- Retrieve email list with filtering
- Fetch email details
- Download attachments
- Extract text from attachments (PDF, DOCX, XLSX, ZIP)

**Key Functions**:
- `list_latest_emails()` — Fetch emails with pagination
- `get_email()` — Retrieve specific email
- `download_attachment()` — Save attachment locally
- `is_social_or_promotional_email()` — Filter spam

**Dependencies**:
- `pypdf` — PDF text extraction
- `python-docx` — Word document processing
- `openpyxl`, `xlrd` — Excel handling
- `lxml` — XML parsing

#### Client Service (`src/services/client_service.py`)
**Responsibilities**:
- User management (CRUD)
- IMAP account management per client
- Credential encryption/decryption
- Client validation

**Key Functions**:
- `create_client()` — Register new client
- `list_clients()` — Retrieve all clients
- `delete_client()` — Remove client
- `update_client_imap()` — Store encrypted IMAP credentials

#### LLM Layer (`llm/`)
**Pattern**: Abstract factory with pluggable implementations

**Base Client** (`llm/baseClient.py`):
```python
class BaseLLMClient:
    def analyze_document(self, content: str) -> dict:
        pass
```

**Gemini Client** (`llm/geminiClient.py`):
- Uses Google Gemini API
- Structures invoice/timesheet data
- Returns JSON with extracted fields

**Used By**: `backend/routers/client.py` endpoint `/emails/{msg_id}/attachments/analyze`

---

### 3. Security & Authentication Layer

#### Password Security (`src/Security/security.py`)
- **Hashing**: PBKDF2 with salt
- **Verification**: Constant-time comparison
- **Encryption**: Fernet (symmetric encryption)

**Functions**:
- `hash_password()` — Hash user passwords
- `verify_password()` — Check password
- `encrypt_password()` — Encrypt IMAP credentials
- `decrypt_password()` — Decrypt IMAP credentials

#### Authentication (`src/Security/auth.py`)
- **Token Generation**: Fernet-encrypted custom tokens
- **Token Format**: JSON payload with `exp` (expiration)
- **Validation**: Token decryption + expiration check

#### Dependencies (`backend/dependencies.py`)
- **Middleware**: Token extraction from headers
- **Role Gates**:
  - `require_admin()` — Admin-only access
  - `require_client()` — Client access
  - `get_current_user()` — Extract user from token

**Token Pattern** (not JWT):
```python
{
    "user_id": 123,
    "role": "admin",
    "exp": 1234567890
}
```
Encrypted with Fernet, passed in `Authorization: Bearer <token>`

---

### 4. Data Access Layer

#### Database Models (`src/Models/`)

**Database** (`src/Models/database.py`):
- SQLite file: `mail.db`
- Auto-initialization on startup
- Seeded with admin user: `admin`/`admin`

**Models** (`src/Models/models.py`):
```
User
├── id (PK)
├── username (unique)
├── password_hash
├── role (admin/client)
└── created_at

Client (extends User)
├── imap_host
├── imap_email
├── imap_password_encrypted
└── status (active/inactive)

Session
├── id (PK)
├── user_id (FK)
├── token
└── expires_at
```

**Model Utils** (`src/Models/modelUtils.py`):
- Helper functions for CRUD operations
- Merged into `models` namespace at import time
- Called via `models.helper_function()`

---

### 5. External Services

#### Gmail (IMAP)
- **Protocol**: IMAP (RFC 3501)
- **Host**: `imap.gmail.com`
- **Authentication**: Email + App Password (encrypted in DB)
- **Data Flow**:
  1. Client provides IMAP credentials
  2. Encrypted and stored in database
  3. On email retrieval, decrypted and used for connection
  4. Attachment data streamed and processed
  5. Credentials never exposed in logs

#### Google Gemini API
- **Purpose**: LLM-based document structuring
- **Authentication**: `GOOGLE_API_KEY` in `.env`
- **Used For**: Invoice/timesheet analysis
- **Endpoint**: Called from `backend/routers/client.py`
- **Response**: Structured JSON with extracted fields

---

## Data Flow

### Email Retrieval Flow
```
Client → API (/client/emails)
  ↓
Authenticate (verify token)
  ↓
Client Service (get client IMAP creds)
  ↓
Decrypt IMAP password
  ↓
Email Service (connect to IMAP)
  ↓
Fetch emails from Gmail
  ↓
Filter (remove social/promotional)
  ↓
Return email list (JSON)
```

### Attachment Analysis Flow
```
Client → API (/client/emails/{id}/attachments/analyze)
  ↓
Authenticate
  ↓
Email Service (download attachment)
  ↓
Extract text (PDF/DOCX/XLSX handler)
  ↓
LLM Layer (Gemini Client)
  ↓
Call Google Gemini API
  ↓
Receive structured JSON
  ↓
Return result to client
```

### User Authentication Flow
```
Client → POST /auth/login
  ↓
Verify username + password (PBKDF2)
  ↓
Generate custom Fernet token
  ↓
Set expiration time
  ↓
Encrypt token
  ↓
Return token to client
  ↓
Client stores token, uses in future requests
  ↓
On each request, validate token via dependencies.py
```

---

## Database Schema (Conceptual)

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT CHECK(role IN ('admin', 'client')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Clients table (inherits from users)
CREATE TABLE clients (
    user_id INTEGER PRIMARY KEY,
    imap_host TEXT NOT NULL,
    imap_email TEXT NOT NULL,
    imap_password_encrypted TEXT NOT NULL,  -- Fernet encrypted
    status TEXT CHECK(status IN ('active', 'inactive')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Sessions table
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    token TEXT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

## Configuration & Environment

### `.env` File
```env
# IMAP Server
IMAP_HOST=imap.gmail.com
IMAP_EMAIL=user@gmail.com
IMAP_PASSWORD=<app-password>

# Encryption
ENCRYPTION_KEY=<fernet-key-auto-generated>

# LLM
GOOGLE_API_KEY=<api-key>

# Optional
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///mail.db
```

**Note**: `ENCRYPTION_KEY` is auto-generated by `security.py` if missing and appended to `.env`.

---

## Deployment Considerations

### Development
- SQLite database sufficient
- Hot-reload via `uvicorn --reload`
- File-based IMAP credentials

### Production
- Migration to PostgreSQL recommended
- Persistent volume for `mail.db` or database server
- Rotate `ENCRYPTION_KEY` periodically
- Use environment variables for secrets (not `.env`)
- API behind reverse proxy (Nginx)
- Rate limiting on auth endpoints
- TLS/SSL enforcement

---

## Testing Architecture

### Test Suite (`verify_app.py`)
- **Scope**: Offline, self-contained tests
- **Database**: Throwaway `test_mail.db`
- **Coverage**: Business logic without IMAP/LLM
- **Execution**: `make test`

**Limitations**:
- No live email fetching
- No LLM API calls
- Database-only validation

---

## Module Dependencies

```
backend/main.py
├── fastapi
├── uvicorn
├── backend/dependencies.py
├── backend/routers/auth.py
├── backend/routers/admin.py
└── backend/routers/client.py

src/climain.py
├── src/cli/admin.py
├── src/cli/client.py
├── src/Security/auth.py
└── src/Models/database.py

src/services/email_service.py
├── pypdf
├── python-docx
├── openpyxl
├── lxml
└── imaplib (stdlib)

src/services/client_service.py
├── src/Models/models.py
└── src/Security/security.py

llm/geminiClient.py
└── google-genai
```

---

## Error Handling

- **Email Connection**: Caught and logged, API returns 500
- **Attachment Processing**: Invalid format returns 422
- **LLM API**: Quota exceeded returns 503
- **Database**: Constraint violations return 400
- **Authentication**: Invalid token returns 401

---

## Performance Notes

- IMAP connections cached per client session
- Attachment streaming (not fully loaded in memory)
- Database indexed on `username`, `user_id`
- Email filtering applied server-side (IMAP)
- LLM calls are blocking (consider async in future)

---

## Future Improvements

1. Async/await for IMAP and API operations
2. Celery task queue for LLM analysis
3. Redis caching for email lists
4. Multi-database support (PostgreSQL, MySQL)
5. OAuth2 instead of custom tokens
6. Webhook notifications for new emails
7. Batch attachment processing
8. Email search and advanced filtering UI
