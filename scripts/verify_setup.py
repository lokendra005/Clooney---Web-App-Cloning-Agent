#!/usr/bin/env python3
"""
Verification script to check if Clooney is set up correctly
"""
import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists"""
    path = Path(filepath)
    if path.exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists"""
    path = Path(dirpath)
    if path.exists() and path.is_dir():
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"❌ {description}: {dirpath} - NOT FOUND")
        return False

def main():
    """Main verification function"""
    print("🔍 Verifying Clooney Setup...")
    print("=" * 50)
    
    checks_passed = 0
    checks_total = 0
    
    # Check core directories
    directories = [
        ("agent", "Agent directory"),
        ("agent/analyzers", "Analyzers directory"),
        ("agent/generators", "Generators directory"),
        ("backend", "Backend directory"),
        ("backend/app", "App directory"),
        ("backend/app/api", "API directory"),
        ("backend/app/models", "Models directory"),
        ("backend/app/schemas", "Schemas directory"),
        ("backend/migrations", "Migrations directory"),
        ("backend/tests", "Tests directory"),
        ("frontend", "Frontend directory"),
        ("scripts", "Scripts directory"),
    ]
    
    print("\n📁 Checking Directories:")
    for dirpath, desc in directories:
        checks_total += 1
        if check_directory_exists(dirpath, desc):
            checks_passed += 1
    
    # Check key files
    files = [
        ("README.md", "Main README"),
        ("AGENT_GUIDE.md", "Agent Guide"),
        ("EVALUATION.md", "Evaluation Guide"),
        (".env.template", "Environment template"),
        ("docker-compose.yml", "Docker Compose"),
        ("agent/orchestrator.py", "Main orchestrator"),
        ("agent/analyzers/api_analyzer.py", "API analyzer"),
        ("agent/generators/openapi_generator.py", "OpenAPI generator"),
        ("agent/generators/schema_generator.py", "Schema generator"),
        ("agent/generators/test_generator.py", "Test generator"),
        ("backend/app/main.py", "FastAPI main"),
        ("backend/app/core/config.py", "Configuration"),
        ("backend/app/core/database.py", "Database setup"),
        ("backend/requirements.txt", "Python requirements"),
        ("backend/Dockerfile", "Backend Dockerfile"),
        ("backend/pytest.ini", "Pytest config"),
        ("backend/migrations/alembic.ini", "Alembic config"),
        ("backend/migrations/env.py", "Alembic env"),
        ("frontend/package.json", "Frontend package.json"),
        ("scripts/setup.sh", "Setup script"),
        ("scripts/run_agent.sh", "Agent runner script"),
    ]
    
    print("\n📄 Checking Key Files:")
    for filepath, desc in files:
        checks_total += 1
        if check_file_exists(filepath, desc):
            checks_passed += 1
    
    # Check Python imports
    print("\n🐍 Checking Python Imports:")
    checks_total += 1
    try:
        sys.path.insert(0, str(Path.cwd()))
        from agent.orchestrator import ClooneyOrchestrator
        print("✅ Agent orchestrator imports successfully")
        checks_passed += 1
    except Exception as e:
        print(f"❌ Agent orchestrator import failed: {e}")
    
    checks_total += 1
    try:
        from backend.app.main import app
        print("✅ FastAPI app imports successfully")
        checks_passed += 1
    except Exception as e:
        print(f"❌ FastAPI app import failed: {e}")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Summary: {checks_passed}/{checks_total} checks passed")
    
    if checks_passed == checks_total:
        print("✅ All checks passed! Setup is complete.")
        return 0
    else:
        print(f"⚠️  {checks_total - checks_passed} check(s) failed. Please review above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())


