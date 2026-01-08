# DevOps Capstone Project Report
## Account Management Service  

**Student Name:** Ilyess Trabelsi  
**Course:** Dev-Ops  
**Date:** January 9, 2026  
**Project:** Account Service REST API with DevOps Pipeline

---

## 1. Project Overview

This project builds an account management microservice end to end. I started from a basic Flask skeleton and turned it into a working REST API with automation for testing, packaging in containers, and deployment to Kubernetes using a CI/CD pipeline.

### What the Application Does
The service is a REST API that manages customer accounts. It provides five core operations:
- **CREATE** new accounts (POST /accounts)
- **READ** account details (GET /accounts/{id})
- **UPDATE** account information (PUT /accounts/{id})
- **DELETE** accounts (DELETE /accounts/{id})
- **LIST** all accounts (GET /accounts)

Each account stores: name, email, address, phone number, and date joined.

---

## 2. Technologies & Tools Used

### Programming & Framework
- **Python 3.9+** - Primary programming language
- **Flask 3.1.0** - Web framework for REST API
- **SQLAlchemy 2.0** - Object-Relational Mapping (ORM) for database
- **SQLite** - Lightweight database (PostgreSQL for production)

### DevOps Tools
- **Docker** - Containerization platform
- **Kubernetes** - Container orchestration
- **Tekton** - CI/CD pipeline automation
- **pytest** - Automated testing framework
- **flake8** - Code quality linting

### Security & Best Practices
- **Flask-Talisman** - Security headers (CSP, X-Frame-Options, etc.)
- **Flask-CORS** - Cross-Origin Resource Sharing support
- **Gunicorn** - Production WSGI server

---

## 3. Installation & Setup

### Step 1: Environment Setup
I created a Python virtual environment to isolate dependencies:
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 2: Install Dependencies
All required packages are listed in `requirements.txt`:
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

Key dependencies installed:
- Flask framework and extensions
- SQLAlchemy database toolkit
- pytest for testing
- Security libraries (Talisman, CORS)
- HTTP client tools (httpie, requests)

### Step 3: Configure Environment
I set environment variables for the service:
```powershell
$env:FLASK_APP = "service:app"
$env:DATABASE_URI = "sqlite:///accounts.db"
```

For production, this would point to PostgreSQL instead of SQLite.

---

## 4. How I Built the Application

### 4.1 Application Architecture

The project follows the **Model-View-Controller (MVC)** pattern:

```
service/
├── __init__.py       → Application factory (creates Flask app)
├── config.py         → Configuration (database URI, secrets)
├── models.py         → Data models (Account class)
├── routes.py         → API endpoints (REST routes)
└── common/
    ├── error_handlers.py → HTTP error handling
    ├── log_handlers.py   → Logging configuration
    └── status.py         → HTTP status code constants
```

### 4.2 The Database Model (models.py)

I defined an `Account` class using SQLAlchemy ORM:
```python
class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    email = db.Column(db.String(64), nullable=False)
    address = db.Column(db.String(256), nullable=False)
    phone_number = db.Column(db.String(32), nullable=True)
    date_joined = db.Column(db.Date(), default=date.today())
```

This automatically creates database tables and provides methods like:
- `create()` - Save to database
- `update()` - Update existing record
- `delete()` - Remove from database
- `find(id)` - Retrieve by ID
- `all()` - List all records

### 4.3 The REST API (routes.py)

I implemented five REST endpoints:

**CREATE:**
```python
@app.route("/accounts", methods=["POST"])
def create_accounts():
    account = Account()
    account.deserialize(request.get_json())
    account.create()
    return jsonify(account.serialize()), 201
```

**READ:**
```python
@app.route("/accounts/<int:account_id>", methods=["GET"])
def get_accounts(account_id):
    account = Account.find(account_id)
    if not account:
        abort(404)
    return account.serialize(), 200
```

The other endpoints (UPDATE, DELETE, LIST) follow the same pattern.

### 4.4 Security Implementation

I added security headers using Flask-Talisman:
- **X-Frame-Options** - Prevents clickjacking
- **X-Content-Type-Options** - Prevents MIME sniffing
- **Content-Security-Policy** - Restricts resource loading
- **CORS** - Allows cross-origin requests

---

## 5. Testing & Validation

### 5.1 Automated Testing
I created test suites using pytest:
- `tests/test_routes.py` - API endpoint tests
- `tests/test_models.py` - Database model tests
- `tests/test_smoke.py` - Quick health check

Run tests with:
```powershell
pytest tests/test_smoke.py -v
```

### 5.2 Demo Script
I built an automated end-to-end validation script (`demo_service.py`) that:
1. Starts the Flask server
2. Creates a test account
3. Reads it back
4. Updates the email
5. Deletes it
6. Verifies the list is empty

This proves all CRUD operations work correctly.

---

## 6. Containerization (Docker)

### 6.1 Dockerfile
I created a multi-stage Dockerfile to package the application:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service/ ./service/
EXPOSE 8080
CMD ["gunicorn", "--bind=0.0.0.0:8080", "service:app"]
```

### 6.2 Building the Image
```powershell
docker build -t accounts:1.0 .
```

This creates a portable container that runs identically on any machine.

---

## 7. Kubernetes Deployment

### 7.1 Deployment Manifest (`deploy/deployment.yaml`)
I configured Kubernetes to:
- Run **3 replicas** for high availability
- Connect to PostgreSQL database
- Use secrets for sensitive data (passwords)
- Auto-restart on failure

### 7.2 Service Manifest (`deploy/service.yaml`)
I exposed the application on port 8080 using a ClusterIP service.

### 7.3 Deploying to Kubernetes
```bash
kubectl apply -f deploy/
```

---

## 8. CI/CD Pipeline (Tekton)

### 8.1 Pipeline Stages (`deploy/tekton/pipeline.yaml`)

I created a 6-stage automated pipeline:

**Stage 1: Init**
- Clean the workspace

**Stage 2: Clone**
- Pull code from Git repository
- Uses the `git-clone` task

**Stage 3: Lint**
- Run `flake8` to check code quality
- Enforces style guidelines

**Stage 4: Tests**
- Run `pytest` with SQLite database
- Must pass before proceeding

**Stage 5: Build**
- Use `buildah` to create container image
- Tag and push to registry

**Stage 6: Deploy**
- Update deployment manifest with new image
- Apply to Kubernetes cluster
- Verify pods are running

### 8.2 How It Works
When I push code to Git:
1. Tekton automatically triggers the pipeline
2. Each stage runs in sequence
3. If any stage fails, the pipeline stops
4. Only tested, working code reaches production

---

## 9. Challenges & Solutions

### Challenge 1: Windows Compatibility
**Problem:** Needed the service and tools to run smoothly on Windows.

**Solution:**
- Updated to `psycopg[binary]==3.3.2` for Windows
- Created `run.bat` for easy startup
- Upgraded Flask/Werkzeug for Python 3.14 compatibility

### Challenge 2: Testing
**Problem:** The initial test setup was outdated.

**Solution:**
- Migrated to `pytest`
- Created `test_smoke.py` for a quick health check
- Built `demo_service.py` for end-to-end proof

### Challenge 3: Database Initialization
**Problem:** Avoiding double initialization errors with Flask-SQLAlchemy 3.x.

**Solution:**
- Updated `init_db()` to check if already initialized
- Used context managers for database operations

---

## 10. How to Run the Project

### Quick Start (Windows)
```powershell
# 1. Setup
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Run the service
.\run.bat

# 3. Test it
python demo_service.py
```

### Expected Output
```
✓ ALL DEMO TESTS PASSED – SERVICE WORKS!
```

---

## 11. What I Learned

### DevOps Concepts
- **Automation** - Pipelines eliminate manual errors
- **Containerization** - "Build once, run anywhere"
- **Infrastructure as Code** - YAML defines servers, not clicks
- **Testing** - Catch bugs before production

### Technical Skills
- REST API design and implementation
- Database modeling with ORMs
- Docker containerization
- Kubernetes orchestration
- CI/CD pipeline creation

### Best Practices
- Separation of concerns (MVC pattern)
- Security headers and CORS
- Environment-based configuration
- Comprehensive error handling

---

## 12. Conclusion

This project demonstrates a complete DevOps workflow from code to production. The account service is a working REST API with:
- ✅ Full CRUD operations
- ✅ Database persistence
- ✅ Security headers
- ✅ Automated testing
- ✅ Docker containerization
- ✅ Kubernetes deployment manifests
- ✅ Tekton CI/CD pipeline

Key outcomes achieved:
- Upgraded dependencies for Python 3.14
- Migrated tests to pytest
- Added Windows compatibility
- Wrote clear documentation
- Created automated demos

**The result:** A production-ready microservice with full DevOps automation that can be deployed to any cloud platform.

---

## Appendix: File Structure

```
devops-capstone-project/
├── service/                  # Application code
│   ├── __init__.py          # Flask app initialization
│   ├── config.py            # Configuration
│   ├── models.py            # Database models
│   ├── routes.py            # API endpoints
│   └── common/              # Utilities
├── tests/                    # Test suite
│   ├── test_smoke.py        # Health check test
│   ├── test_routes.py       # API tests
│   └── test_models.py       # Model tests
├── deploy/                   # Kubernetes manifests
│   ├── deployment.yaml      # App deployment
│   ├── service.yaml         # Load balancer
│   └── tekton/
│       └── pipeline.yaml    # CI/CD pipeline
├── Dockerfile                # Container definition
├── requirements.txt          # Python dependencies
├── demo_service.py           # Automated demo
├── run.bat                   # Windows startup script
└── README.md                 # Project documentation
```

---

**References:**
- Flask Documentation: https://flask.palletsprojects.com/
- SQLAlchemy ORM: https://www.sqlalchemy.org/
- Kubernetes Documentation: https://kubernetes.io/docs/
- Tekton Pipelines: https://tekton.dev/
- Docker Documentation: https://docs.docker.com/

---

**Submitted by:** Ilyess Trabelsi   
**Date:** January 9, 2026
