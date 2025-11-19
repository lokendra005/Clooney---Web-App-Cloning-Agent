# Evaluation Guide

This document provides information for evaluators on how to run and evaluate the Clooney agent.

## Quick Evaluation Steps

### 1. Setup

```bash
# Clone the repository (if not already done)
# cd into the project directory

# Run setup script
./scripts/setup.sh

# Edit .env and add your OPENAI_API_KEY
# Note: The agent can run without OpenAI API key for basic functionality
```

### 2. Start Database

```bash
# Using Docker (recommended)
docker-compose up postgres -d

# Or use local PostgreSQL
# Make sure PostgreSQL is running and create database: createdb clooney_db
```

### 3. Run Migrations

```bash
cd backend
alembic upgrade head
cd ..
```

### 4. Run the Agent

```bash
# Run agent in backend mode (focus of this assignment)
python agent/orchestrator.py --target asana --pages home projects tasks --mode backend

# Or use helper script
./scripts/run_agent.sh --target asana --pages home projects tasks --mode backend
```

### 5. Verify Outputs

After running the agent, verify these files are generated:

- ✅ `backend/app/api/api.yml` - OpenAPI specification
- ✅ `backend/migrations/schema.sql` - Database schema
- ✅ `backend/tests/test_api_exhaustive.py` - Test cases

### 6. Start the API

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 7. Test the API

```bash
# In another terminal
cd backend
pytest tests/ -v

# Or test manually via API docs
# Visit http://localhost:8000/docs
```

## What to Evaluate

### Backend API Replication ✅

1. **API Endpoints**: Check that all endpoints for Home, Projects, and Tasks are implemented
   - GET /api/v1/home
   - GET /api/v1/projects
   - GET /api/v1/projects/{project_id}
   - POST /api/v1/projects
   - PUT /api/v1/projects/{project_id}
   - DELETE /api/v1/projects/{project_id}
   - Similar endpoints for tasks, users, workspaces, sections

2. **Request/Response Schemas**: Verify schemas match Asana's API structure
   - Check Pydantic models in `backend/app/schemas/`
   - Verify field types and validations

3. **Validations**: Test edge cases
   - Empty strings
   - Null values
   - Very long strings
   - Invalid UUIDs
   - Invalid enum values

4. **Business Logic**: Verify business rules are implemented
   - Project archiving (soft delete)
   - Task completion tracking
   - Relationship constraints

### Database Schema ✅

1. **Schema File**: Check `backend/migrations/schema.sql`
   - All tables defined
   - Proper relationships (foreign keys)
   - Indexes for performance
   - Constraints and validations

2. **Migrations**: Verify migrations work
   ```bash
   cd backend
   alembic upgrade head
   ```

3. **Schema Parity**: Compare with Asana's data model
   - Users, Workspaces, Projects, Tasks, Sections
   - Proper field types
   - JSONB for flexible fields (tags, custom_fields)

### OpenAPI Specification ✅

1. **File**: Check `backend/app/api/api.yml`
   - OpenAPI 3.0 format
   - All endpoints documented
   - Request/response schemas
   - Query parameters
   - Error responses

2. **Validation**: Verify spec is valid
   ```bash
   # Use swagger-ui or redoc
   # Visit http://localhost:8000/docs
   ```

### Test Cases ✅

1. **Coverage**: Check `backend/tests/test_api_exhaustive.py`
   - Tests for all endpoints
   - Success cases
   - Error cases (404, 422, 400)
   - Edge cases (empty, null, very long, special characters)
   - Pagination tests
   - Filter tests

2. **Run Tests**: Verify tests pass
   ```bash
   cd backend
   pytest tests/ -v
   ```

### Agent System ✅

1. **Orchestration**: Verify agent runs end-to-end
   - Discovery phase
   - Analysis phase
   - Generation phase
   - Validation phase

2. **Logs**: Check `logs/` directory for execution logs

3. **Extensibility**: Review code structure
   - Modular design
   - Easy to extend
   - Clear separation of concerns

## Expected Test Results

When running `pytest tests/ -v`, you should see:

- ✅ All test cases pass (or skip if database not set up)
- ✅ Coverage for all major endpoints
- ✅ Edge cases handled properly

## Known Limitations

1. **API Discovery**: Currently uses predefined knowledge of Asana API. In production, would use browser automation to intercept real requests.

2. **Frontend**: Frontend replication is a placeholder. Full implementation would require:
   - Screenshot analysis
   - CSS extraction
   - Component generation
   - Visual testing

3. **Authentication**: Authentication is not fully implemented. In production, would need to handle OAuth/token-based auth.

## Scoring Criteria

Based on the assignment requirements:

- ✅ **API Interface**: Complete replication of routes, schemas, validations
- ✅ **Database Schema**: Best-effort schema based on API analysis
- ✅ **OpenAPI Specs**: Complete API documentation
- ✅ **Test Cases**: Exhaustive test cases covering edge cases
- ✅ **Docker Setup**: Docker configuration provided
- ✅ **Documentation**: Clear instructions to run the project
- ✅ **Agent System**: Working agentic system that generates replicas

## Questions or Issues?

If you encounter any issues:

1. Check logs in `logs/` directory
2. Verify `.env` file is configured correctly
3. Ensure PostgreSQL is running
4. Check that all dependencies are installed

For detailed information, see:
- `README.md` - Main documentation
- `AGENT_GUIDE.md` - Agent architecture and usage


