# Clooney Agent Guide

## Overview

The Clooney agent is an intelligent system that analyzes web applications and generates replicas. This guide explains how to use and extend the agent.

## Architecture

The agent consists of several key components:

1. **Orchestrator** (`agent/orchestrator.py`): Main coordinator that manages the replication workflow
2. **API Analyzer** (`agent/analyzers/api_analyzer.py`): Discovers and analyzes API endpoints
3. **Generators**:
   - `openapi_generator.py`: Generates OpenAPI specifications
   - `schema_generator.py`: Generates database schemas
   - `test_generator.py`: Generates exhaustive test cases
   - `code_generator.py`: Generates frontend code (placeholder)

## Workflow

The agent follows a 4-phase workflow:

### Phase 1: Discovery
- Analyzes target web application
- Intercepts network requests (in production)
- Extracts API endpoint information
- Currently uses predefined knowledge of Asana API structure

### Phase 2: Analysis
- Processes discovered API specifications
- Identifies patterns (CRUD, pagination, filtering)
- Extracts validation rules
- Determines business logic rules

### Phase 3: Generation
- Generates OpenAPI specification (`api.yml`)
- Creates database schema SQL (`schema.sql`)
- Generates comprehensive test cases
- Optionally generates frontend code

### Phase 4: Validation
- Runs test suite
- Validates API responses
- Compares with original application

## Usage

### Basic Usage

```bash
# Run agent for backend replication
python agent/orchestrator.py --target asana --pages home projects tasks --mode backend

# Run agent for full replication
python agent/orchestrator.py --target asana --pages home projects tasks --mode full
```

### Command Line Arguments

- `--target`: Target application to replicate (default: "asana")
- `--pages`: List of pages to replicate (default: ["home", "projects", "tasks"])
- `--mode`: Replication mode - "backend", "frontend", or "full" (default: "backend")

## Extending the Agent

### Adding New API Analyzers

To add support for analyzing different aspects of APIs:

1. Create a new analyzer in `agent/analyzers/`
2. Implement analysis methods
3. Register in `orchestrator.py`

Example:
```python
class CustomAnalyzer:
    async def analyze(self, pages: List[str]) -> Dict[str, Any]:
        # Your analysis logic
        pass
```

### Adding New Generators

To add new code generators:

1. Create a new generator in `agent/generators/`
2. Implement generation methods
3. Register in `orchestrator.py`

Example:
```python
class CustomGenerator:
    async def generate(self, analyzed_data: Dict[str, Any]):
        # Your generation logic
        pass
```

### Customizing Test Generation

The test generator (`test_generator.py`) can be extended to:

- Add new test case patterns
- Customize edge case testing
- Add integration test generation

### Adding Frontend Generation

The `code_generator.py` is currently a placeholder. To implement:

1. Analyze UI components from target application
2. Extract CSS/styling information
3. Generate React/Next.js components
4. Generate Tailwind CSS classes
5. Create visual test cases

## Output Files

After running the agent, check:

- `backend/app/api/api.yml`: OpenAPI 3.0 specification
- `backend/migrations/schema.sql`: Database schema SQL
- `backend/tests/test_api_exhaustive.py`: Comprehensive test cases
- `logs/clooney_*.log`: Agent execution logs

## Advanced Configuration

### Environment Variables

Set these in `.env`:

- `OPENAI_API_KEY`: For LLM-powered code generation (future)
- `TARGET_BASE_URL`: Base URL of target application
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

### Customizing Analysis

Modify `api_analyzer.py` to:

- Add custom endpoint discovery logic
- Implement dynamic API interception
- Add support for GraphQL APIs
- Handle authentication flows

## Troubleshooting

### Agent Fails to Start

- Check Python version (3.9+)
- Verify all dependencies installed
- Check `.env` file exists

### No Output Generated

- Check logs in `logs/` directory
- Verify target application is accessible
- Ensure database is running (for schema generation)

### Test Generation Issues

- Verify API endpoints are correctly analyzed
- Check that schemas are properly extracted
- Review test generator patterns

## Future Enhancements

Planned improvements:

1. **Dynamic API Discovery**: Use Playwright/Selenium to intercept real network requests
2. **LLM-Powered Generation**: Use GPT-4 to generate more accurate code
3. **Visual UI Analysis**: Analyze screenshots to replicate UI pixel-perfect
4. **Business Logic Extraction**: Use LLM to understand complex business rules
5. **Incremental Updates**: Update replica when target application changes

## Contributing

To contribute:

1. Follow the existing code structure
2. Add comprehensive tests
3. Update documentation
4. Follow Python best practices (PEP 8)


