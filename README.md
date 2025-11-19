# Clooney - Web App Cloning Agent

An agentic system that automates the replication of web applications, focusing on API interfaces, pixel-perfect UI/UX, and data schemas.

## Overview

Clooney is designed to replicate web applications by:
- Analyzing API endpoints, request/response schemas, validations, and business logic
- Replicating pixel-perfect UI/UX with React/Next.js and Tailwind
- Generating database schemas based on API resources

## Project Structure

```
├── backend/              # FastAPI backend application
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   └── core/        # Core configuration
│   ├── tests/           # Test cases
│   ├── migrations/      # Database migrations
│   └── requirements.txt
├── frontend/            # React/Next.js frontend
│   ├── src/
│   ├── tests/          # Visual tests with Playwright
│   └── package.json
├── agent/               # Agentic system core
│   ├── analyzers/      # API and UI analyzers
│   ├── generators/     # Code generators
│   └── orchestrator.py # Main orchestrator
├── docker/             # Docker configurations
├── .env.template       # Environment variables template
└── README.md
```

## Prerequisites

- Python 3.9+
- Node.js 18+
- Docker (optional, for containerized setup)
- OpenAI API key (or other LLM provider)

## Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# Run setup script
./scripts/setup.sh

# Edit .env and add your OPENAI_API_KEY
# Then start PostgreSQL (or use Docker)
docker-compose up postgres -d

# Run migrations
cd backend && alembic upgrade head && cd ..

# Run the agent
./scripts/run_agent.sh --target asana --pages home projects tasks --mode backend
```

### Option 2: Manual Setup

#### 1. Clone and Setup Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies (optional)
cd ../frontend
npm install
cd ..
```

#### 2. Configure Environment Variables

Copy `.env.template` to `.env` and fill in your API keys:

```bash
cp .env.template .env
```

Edit `.env` and add:
```
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/clooney_db
```

#### 3. Start Database

**Using Docker (Recommended):**
```bash
docker-compose up postgres -d
```

**Or install PostgreSQL locally:**
- Install PostgreSQL 15+
- Create database: `createdb clooney_db`
- Update DATABASE_URL in `.env`

#### 4. Run Database Migrations

```bash
cd backend
alembic upgrade head
cd ..
```

#### 5. Run the Agent

The agent can be run in two modes:

**Mode 1: Backend Only (Recommended for this assignment)**
```bash
python agent/orchestrator.py --target asana --pages home projects tasks --mode backend
```

**Mode 2: Full Replication (Backend + Frontend)**
```bash
python agent/orchestrator.py --target asana --pages home projects tasks --mode full
```

**Or use the helper script:**
```bash
./scripts/run_agent.sh --target asana --pages home projects tasks --mode backend
```

### 5. Run Backend API

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### 6. Run Frontend (if generated)

```bash
cd frontend
npm run dev
```

Frontend will be available at `http://localhost:3000`

### 7. Run Tests

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend visual tests
cd frontend
npm run test:visual
```

## Docker Setup

```bash
# Build and run all services
docker-compose up --build

# Run only backend
docker-compose up backend

# Run only frontend
docker-compose up frontend
```

## Agent Workflow

1. **Discovery Phase**: Analyzes target web application (Asana)
   - Intercepts network requests
   - Analyzes API endpoints
   - Extracts request/response schemas

2. **Analysis Phase**: Processes discovered information
   - Identifies patterns and business logic
   - Maps relationships between endpoints
   - Determines validation rules

3. **Generation Phase**: Creates replica components
   - Generates FastAPI endpoints
   - Creates database schemas
   - Generates OpenAPI specifications
   - Creates comprehensive test cases

4. **Validation Phase**: Tests the replica
   - Runs exhaustive test cases
   - Validates API responses
   - Compares with original application

## Output Files

After running the agent, you'll find:

- `backend/app/api/api.yml` - OpenAPI specification
- `backend/migrations/schema.sql` - Database schema
- `backend/tests/` - Exhaustive test cases
- `frontend/src/` - Replicated UI components (if frontend mode)

## Evaluation Focus

This implementation focuses on:
- **Backend API Replication**: Complete API interface replication
- **Database Schema**: Best-effort schema based on API analysis
- **Test Coverage**: Exhaustive test cases covering edge cases
- **OpenAPI Specs**: Complete API documentation

## Notes

- The agent requires access to the target application (Asana) for analysis
- API keys for LLM services are required for code generation
- The system makes logical assumptions where exact schemas cannot be determined
- Focus is on Home, Projects, and Tasks pages of Asana

## Troubleshooting

### Database Connection Issues
Ensure PostgreSQL is running and credentials in `.env` are correct.

### API Key Issues
Verify your OpenAI API key is set correctly in `.env` file.

### Port Conflicts
Change ports in `docker-compose.yml` or use different ports when running manually.

## License

MIT License

