# Multi-Tenant IMAP Email Manager

**System-Independent • Production-Ready • Cloud-Deployable**

A Python application for reading emails from Gmail/IMAP servers, extracting attachments (PDF, DOCX, XLSX), and structuring documents using Google Gemini LLM.

## Quick Start (Any System)

```bash
# 1. Clone
git clone <repo-url>
cd 1stAgent

# 2. Automatic setup (detects OS automatically)
python setup.py

# 3. Configure
cp .env.example .env
nano .env  # Add your IMAP credentials

# 4. Run
make run           # CLI
uvicorn backend.main:app --reload  # API
```

## Key Features

✅ **System-Independent**
- Works on Windows, Linux, macOS
- Automatic OS detection
- No hardcoded paths

✅ **Production-Ready**
- SQLite for development
- PostgreSQL/MySQL for production
- Comprehensive deployment guide
- Security best practices

✅ **Flexible Configuration**
- `.env` file for development
- Environment variables for production
- Multiple database backends
- Cloud-ready (AWS, Azure, GCP, etc.)

## Documentation

| Document | Purpose |
|----------|---------|
| [APPLICATION.md](docs/APPLICATION.md) | Features, API endpoints, quick start |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, components, data flow |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Production setup, Linux, Docker, monitoring |
| [PRODUCTION_READY.md](PRODUCTION_READY.md) | System-independent setup explained |
| [.env.example](.env.example) | Configuration template |

## Supported Platforms

| OS | Python | Status |
|----|--------|--------|
| Windows 10/11 | 3.12+ | ✅ Tested |
| Ubuntu/Debian | 3.12+ | ✅ Tested |
| CentOS/RHEL | 3.12+ | ✅ Supported |
| macOS | 3.12+ | ✅ Supported |
| Docker | 3.12 | ✅ Ready |
| AWS/Azure/GCP | 3.12+ | ✅ Ready |

## Project Structure

```
backend/
  ├── main.py              # FastAPI entry
  ├── dependencies.py      # Auth middleware
  ├── routers/             # API endpoints
  ├── scripts/             # Utilities
  ├── src/
  │   ├── climain.py       # CLI entry
  │   ├── config.py        # Configuration
  │   ├── cli/
  │   ├── Models/
  │   ├── Security/
  │   └── services/
  └── llm/                 # Gemini integration

docs/
  ├── APPLICATION.md       # User guide
  ├── ARCHITECTURE.md      # Technical design
  └── DEPLOYMENT.md        # Production guide

mail.db                     # Database (SQLite)
.env                        # Configuration
```

## Configuration

All settings are in `.env` or environment variables:

```env
DATABASE_TYPE=sqlite       # sqlite, postgresql, mysql
IMAP_HOST=imap.gmail.com
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

See [.env.example](.env.example) for all options.

## Running

### Development
```bash
# CLI
make run

# API (with auto-reload)
make dev

# Tests
make test
```

### Production
```bash
# Setup (see DEPLOYMENT.md)
python setup.py

# Configure for production
nano .env  # DATABASE_TYPE=postgresql, API_DEBUG=false

# Systemd service (Linux)
sudo systemctl start 1stagent-api

# Docker
docker-compose up
```

## Security

- ✅ PBKDF2 password hashing
- ✅ Fernet encryption for credentials
- ✅ Role-based access control
- ✅ HTTPS/SSL recommended
- ✅ Firewall protection recommended

**Before production:**
1. Change `DEFAULT_ADMIN_PASSWORD` in `.env`
2. Generate secure `ENCRYPTION_KEY`
3. Use PostgreSQL instead of SQLite
4. Enable HTTPS with reverse proxy
5. See security checklist in [DEPLOYMENT.md](docs/DEPLOYMENT.md)

## API Endpoints

```
POST   /auth/login           # User login
GET    /client/emails        # List emails
GET    /client/emails/{id}   # Email details
GET    /admin/clients        # Admin: list clients
POST   /admin/clients        # Admin: create client
```

Full API docs at `http://localhost:8000/docs` (Swagger UI)

## Deployment

### Linux (Recommended)
```bash
# See docs/DEPLOYMENT.md for:
- Systemd service setup
- Nginx reverse proxy
- SSL/TLS with Let's Encrypt
- Database setup
- Monitoring
```

### Docker
```bash
docker-compose up
```

### Cloud (AWS/Azure/GCP)
- See docs/DEPLOYMENT.md for examples
- Environment variables manage configuration
- No local files needed
- Auto-scales with workers

## Database Support

| Type | Development | Production | Setup |
|------|-------------|-----------|-------|
| SQLite | ✅ | ❌ | Auto |
| PostgreSQL | ❌ | ✅ | Manual |
| MySQL | ❌ | ✅ | Manual |

## System Requirements

- Python 3.12+
- 2GB RAM minimum (4GB+ recommended)
- 10GB disk space
- Internet access for IMAP/LLM

## Troubleshooting

### "Module not found"
```bash
pip install -e .
```

### Database locked
- Close other instances
- For production: migrate to PostgreSQL

### Cannot connect to IMAP
- Verify IMAP_HOST in .env
- For Gmail: use App Passwords
- Check firewall

See [PRODUCTION_READY.md](PRODUCTION_READY.md) for more troubleshooting.

## Support

- **Setup Issues**: See [setup.py](setup.py) and [APPLICATION.md](docs/APPLICATION.md)
- **Architecture**: See [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Deployment**: See [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **Configuration**: See [.env.example](.env.example)

## License

[Add your license here]

## Contributing

[Add contributing guidelines here]

---

**Ready to deploy?** Start with [PRODUCTION_READY.md](PRODUCTION_READY.md)

**Questions?** Check [docs/](docs/) folder

**Need help?** See [DEPLOYMENT.md](docs/DEPLOYMENT.md) troubleshooting section
