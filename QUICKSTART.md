# Quick Start Guide

Get Clooney up and running in 5 minutes!

## Prerequisites

- Python 3.9+ installed
- Docker installed (for database)
- OpenAI API key (optional, for future LLM features)

## Step-by-Step Setup

### 1. Setup Environment (1 minute)

```bash
# Run automated setup script
./scripts/setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
cd backend && pip install -r requirements.txt && cd ..
```

### 2. Configure Environment (30 seconds)

```bash
# Copy template and edit
cp .env.template .env

# Edit .env and add your OPENAI_API_KEY (optional for now)
# DATABASE_URL is already configured for Docker
```

### 3. Start Database (30 seconds)

```bash
# Using Docker (recommended)
docker-compose up postgres -d

# Wait a few seconds for database to be ready
sleep 5
```

### 4. Run Migrations (30 seconds)

```bash
cd backend
alembic upgrade head
cd ..
```

### 5. Run the Agent (1 minute)

```bash
# Run agent to generate API specs, schema, and tests
python agent/orchestrator.py --target asana --pages home projects tasks --mode backend

# Or use helper script
./scripts/run_agent.sh --target asana --pages home projects tasks --mode backend
```

### 6. Start the API (30 seconds)

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 7. Verify Everything Works (1 minute)

**In a new terminal:**

```bash
# Run tests
cd backend
pytest tests/ -v

# Or test manually via browser
# Visit http://localhost:8000/docs
```

## Expected Output

After running the agent, you should see:

- ✅ `backend/app/api/api.yml` - OpenAPI specification
- ✅ `backend/migrations/schema.sql` - Database schema
- ✅ `backend/tests/test_api_exhaustive.py` - Test cases

## Quick Test

```bash
# Test the API
curl http://localhost:8000/health
# Should return: {"status":"healthy"}

# Test users endpoint
curl http://localhost:8000/api/v1/users
# Should return: []

# Create a workspace
curl -X POST http://localhost:8000/api/v1/workspaces \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Workspace"}'
```

## Troubleshooting

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# If not running, start it
docker-compose up postgres -d
```

### Import Errors

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
cd backend && pip install -r requirements.txt && cd ..
```

### Port Already in Use

```bash
# Change port in .env or use different port
uvicorn app.main:app --reload --port 8001
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Read Documentation**: Check README.md and AGENT_GUIDE.md
3. **Run Tests**: `cd backend && pytest tests/ -v`
4. **Review Generated Files**: Check outputs in backend/

## What's Included

✅ Complete FastAPI backend with all CRUD endpoints
✅ Database schema with migrations
✅ OpenAPI specification
✅ Comprehensive test suite
✅ Docker setup
✅ Agentic system for replication

## Need Help?

- Check `README.md` for detailed documentation
- Check `EVALUATION.md` for evaluation criteria
- Check `AGENT_GUIDE.md` for agent architecture
- Check logs in `logs/` directory

Happy coding! 🚀


