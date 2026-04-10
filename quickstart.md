# Quick Start Guide

This guide will help you get the Family Tree SaaS platform up and running locally for development and testing.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Running Tests](#running-tests)
6. [Development Workflow](#development-workflow)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- **Docker**: 20.10+ - [Install](https://docs.docker.com/get-docker/)
- **Docker Compose**: 2.0+ - [Install](https://docs.docker.com/compose/install/)
- **Git**: 2.0+ - [Install](https://git-scm.com/downloads)
- **Node.js**: 18+ - [Download](https://nodejs.org/)
- **Python**: 3.11+ - [Download](https://www.python.org/downloads/)

### Optional Software

- **PostgreSQL Client**: pgAdmin, DBeaver, or psql command-line
- **Redis Client**: redis-cli
- **API Testing Tool**: Postman, Insomnia, or curl
- **Code Editor**: VS Code, WebStorm, or PyCharm

### System Requirements

- **Minimum**:
  - 4 CPU cores
  - 8 GB RAM
  - 20 GB free disk space

- **Recommended**:
  - 8 CPU cores
  - 16 GB RAM
  - 40 GB free disk space

## Installation

### 1. Clone the Repository

```bash
# Clone the repository
git clone https://github.com/tingwing/familyTree.git

# Navigate into the project directory
cd familyTree
# Switch to the development branch
git checkout 001-family-tree-saas
```

### 2. Environment Setup

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your local settings
nano .env
```

Update these values in `.env`:

```bash
# Database (use default values for local development)
DATABASE_URL=postgresql://familytree:familytree@localhost:5432/familytree

# Redis (use default values for local development)
REDIS_URL=redis://localhost:6379/0

# Application
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
SECRET_KEY=dev-secret-key-change-in-production

# JWT
JWT_SECRET_KEY=dev-jwt-secret-change-in-production
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS (allow all origins for development)
ALLOWED_ORIGINS=*
ALLOWED_CREDENTIALS=true
```

### 3. Start Services with Docker Compose

```bash
# Build and start all services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild services (after code changes)
docker-compose up -d --build

# Stop and remove all containers and volumes
docker-compose down -v
```

This will start:
- **PostgreSQL** on port 5432
- **Redis** on port 6379
- **Backend API** on port 8000
- **Frontend** on port 3000

### 4. Verify Services

Check that all services are running:

```bash
# Check Docker containers
docker-compose ps

# Expected output:
NAME                IMAGE                                STATUS
postgres             postgres:15-alpine                Up
redis               redis:7-alpine                     Up
backend              familytree-backend:latest            Up
frontend             familytree-frontend:latest            Up
```

### 5. Access the Application

- **Frontend**: Open http://localhost:3000 in your browser
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **ReDoc**: http://localhost:8000/redoc

## Configuration

### Backend Configuration

The backend uses FastAPI with the following configuration:

**Settings File**: `backend/src/config/settings.py`

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    # Application
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # JWT
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_access_token_expire_minutes: int = Field(default=60, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # CORS
    allowed_origins: list = Field(default=["*"], env="ALLOWED_ORIGINS")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
```

### Frontend Configuration

The frontend uses Vite with the following configuration:

**Config File**: `frontend/vite.config.ts`

```typescript
import { defineConfig } from 'vite'

export default defineConfig({
  server: {
    port: 3000,
  },
  plugins: [],
  resolve: {
    alias: {
      '@': '/src',
    },
  },
  define: {
    'process.env.VITE_API_BASE_URL': JSON.stringify('http://localhost:8000/api/v1'),
  },
})
```

## Running the Application

### Development Workflow

1. **Start services**:
   ```bash
   docker-compose up -d
   ```

2. **Open API documentation**:
   Navigate to http://localhost:8000/docs

3. **Test endpoints**:
   Use the built-in Swagger UI to test API endpoints

4. **Open frontend**:
   Navigate to http://localhost:3000

5. **Make changes**:
   Edit code and see changes reflected (hot reload for frontend, restart for backend)

### Hot Reloading

The development server supports hot module replacement (HMR):

- **Frontend**: Changes to `.tsx`, `.ts`, `.css` files are automatically reloaded
- **Backend**: Python files need manual restart (Ctrl+C and `docker-compose up -d`)

### Database Access

Connect to PostgreSQL database:

```bash
# Using psql
docker exec -it postgres psql -U familytree -d familytree

# Using pgAdmin (optional)
# Open http://localhost:8080 in browser
# Username: familytree
# Password: familytree
# Database: familytree
```

### Redis Access

Connect to Redis:

```bash
# Using redis-cli
docker exec -it redis redis-cli

# Or from host (if port mapped)
redis-cli -h localhost -p 6379

# Test connection
PING
```

## Running Tests

### Backend Tests

```bash
# Run all backend tests with coverage
cd backend
pytest --cov=src --cov-report=html tests/

# Run specific test file
pytest tests/unit/test_family_tree_service.py -v

# Run with verbose output
pytest -v --tb=short

# Run with debug mode
pytest --pdb

# View coverage report
# Open htmlcov/index.html in browser
```

### Frontend Tests

```bash
# Run all frontend tests
cd frontend
npm run test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch

# Run specific test file
npm run test -- MemberCard

# Run tests for specific component
npm run test -- -- --grep "FamilyTreeCard"
```

### Test Coverage Goals

- **Backend**: 70% code coverage minimum
- **Frontend**: 70% code coverage minimum

View coverage reports:
- Backend: `backend/htmlcov/index.html`
- Frontend: `frontend/coverage/index.html`

## Development Workflow

### Git Workflow

```bash
# Create a new feature branch
git checkout -b feature/add-member-list

# Make your changes
git add .

# Commit with descriptive message
git commit -m "feat: Add member list with pagination"

# Push to remote
git push origin feature/add-member-list

# Create pull request on GitHub
# Visit https://github.com/tingwing/familyTree/pull/new
```

### Code Quality Checks

Before committing:

```bash
# Backend: Run linters and formatters
cd backend
ruff check .
black --check .
mypy src/
pytest tests/

# Frontend: Run linters and formatters
cd frontend
npm run lint
npm run format
npm run type-check
```

### Pre-commit Hooks

Set up pre-commit hooks for automatic checks:

```bash
# Install pre-commit
pip install pre-commit

# Initialize
cd familyTree
pre-commit install

# This will run configured checks before each commit
```

### Common Development Commands

```bash
# Start everything
docker-compose up -d

# View logs
docker-compose logs -f backend

# Restart backend
docker-compose restart backend

# Rebuild after dependency changes
docker-compose up -d --build

# Clean up
docker-compose down -v
docker-compose down -v --rmi all

# Check container resource usage
docker stats
```

### Database Migrations

```bash
# Create a new migration
cd backend
alembic revision --autogenerate -m "Add member photos"

# Generate migration script
alembic revision --autogenerate -m "Add member photos"

# Upgrade database
alembic upgrade head

# Check current version
alembic current

# Rollback migration
alembic downgrade base
```

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

**Error**: `Bind for 0.0.0.0:3000 failed: port is already allocated`

**Solution**:
```bash
# Find process using port 3000
lsof -i :3000

# Kill the process
kill -9 <PID>

# Or change frontend port in vite.config.ts
server: {
  port: 3001,  # Use different port
}
```

#### 2. Database Connection Failed

**Error**: `sqlalchemy.exc.OperationalError: could not connect to server`

**Solutions**:
```bash
# Check if PostgreSQL is running
docker-compose ps

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Verify DATABASE_URL in .env
echo $DATABASE_URL

# Test connection manually
docker exec -it backend python -c "
from backend.db.connection import get_db_session
db = get_db_session()
db.execute('SELECT 1')
print('Connection successful!')
"
```

#### 3. Module Not Found

**Error**: `ModuleNotFoundError: No module named 'backend'`

**Solution**:
```bash
# Check PYTHONPATH
echo $PYTHONPATH

# Add project root to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or use python -m
python -m backend.main

# Install dependencies
pip install -r requirements.txt
```

#### 4. Frontend Build Failed

**Error**: `Error: Cannot find module '...'`

**Solution**:
```bash
# Clean node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Or clear cache
npm cache clean --force
npm install

# Check Node.js version
node --version  # Should be 18+
```

#### 5. Docker Volume Permission Issues

**Error**: `ERROR: for database  ... permission denied`

**Solution**:
```bash
# Fix volume permissions
sudo chown -R $(whoami):$(whoami) ./data

# Or use Docker with user namespaces
# Add user: $(id -u) in docker-compose.yml for each service
```

#### 6. Environment Variables Not Loading

**Error**: `pydantic_settings.BaseSettings.__init__ ... ValidationError`

**Solution**:
```bash
# Verify .env file exists
ls -la .env

# Check for required variables
grep -E "^[A-Z_.*=" .env

# Use .env.example as template
diff .env .env.example

# Check for typos in variable names
# DATABASE_URL vs DATABASEURL
```

### Getting Help

If you encounter issues not covered here:

1. **Check the logs**:
   ```bash
   docker-compose logs -f backend
   docker-compose logs -f frontend
   ```

2. **Review the documentation**:
   - API docs: http://localhost:8000/docs
   - Project README: /home/wing/familyTree/README.md
   - Deployment guide: docs/deployment.md

3. **Search existing issues**:
   https://github.com/tingwing/familyTree/issues

4. **Check system resources**:
   ```bash
   docker stats
   df -h
   free -h
   ```

5. **Ask for help**:
   - GitHub Issues: https://github.com/tingwing/familyTree/issues/new
   - Email: support@familytree.com
   - Discord: #familytree-support

## Next Steps

After successfully setting up:

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Create a test account**: Use the registration endpoint
3. **Create a family tree**: Test the family tree creation flow
4. **Add members**: Test member addition with relationships
5. **Test visualizations**: Try different chart formats
6. **Review the codebase**: Familiarize yourself with the structure
7. **Set up your IDE**: Configure linting, formatting, and type checking

Happy coding! 🚀
