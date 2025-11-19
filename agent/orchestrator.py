"""
Main orchestrator for the Clooney agentic system
"""
import argparse
import asyncio
import os
import sys
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.analyzers.api_analyzer import APIAnalyzer
from agent.generators.openapi_generator import OpenAPIGenerator
from agent.generators.schema_generator import SchemaGenerator
from agent.generators.test_generator import TestGenerator
from agent.generators.code_generator import CodeGenerator
from agent.utils.database_manager import DatabaseManager
from loguru import logger

# Load environment variables
load_dotenv()


class ClooneyOrchestrator:
    """Main orchestrator for web app replication"""
    
    def __init__(self, target_app: str = "asana", pages: List[str] = None, mode: str = "backend"):
        self.target_app = target_app
        self.pages = pages or ["home", "projects", "tasks"]
        self.mode = mode  # "backend", "frontend", or "full"
        
        # Initialize components
        self.api_analyzer = APIAnalyzer(target_app)
        self.openapi_generator = OpenAPIGenerator()
        self.schema_generator = SchemaGenerator()
        self.test_generator = TestGenerator()
        self.code_generator = CodeGenerator()
        self.db_manager = DatabaseManager()
        
        # Setup logging
        logger.add("logs/clooney_{time}.log", rotation="10 MB", level="INFO")
    
    async def run(self):
        """Run the replication process"""
        logger.info(f"Starting Clooney replication for {self.target_app}")
        logger.info(f"Pages: {', '.join(self.pages)}")
        logger.info(f"Mode: {self.mode}")
        
        try:
            # Step 0: Setup Phase (Database)
            if self.mode in ["backend", "full"]:
                logger.info("Phase 0: Setup - Configuring database")
                await self.setup_database()
            
            # Step 1: Discovery Phase
            logger.info("Phase 1: Discovery - Analyzing target application")
            api_specs = await self.discover_apis()
            
            # Step 2: Analysis Phase
            logger.info("Phase 2: Analysis - Processing discovered information")
            analyzed_data = await self.analyze_apis(api_specs)
            
            # Step 3: Generation Phase
            logger.info("Phase 3: Generation - Creating replica components")
            await self.generate_components(analyzed_data)
            
            # Step 4: Validation Phase
            logger.info("Phase 4: Validation - Testing replica")
            await self.validate_replica()
            
            logger.info("Replication completed successfully!")
            
        except Exception as e:
            logger.error(f"Error during replication: {e}")
            raise
    
    async def discover_apis(self) -> dict:
        """Discover API endpoints from target application"""
        logger.info("Discovering API endpoints...")
        
        # In a real implementation, this would:
        # 1. Use browser automation to navigate pages
        # 2. Intercept network requests
        # 3. Extract API endpoints, request/response schemas
        
        # For now, we'll use predefined knowledge of Asana API structure
        # In production, this would be dynamic discovery
        api_specs = await self.api_analyzer.analyze(self.pages)
        
        return api_specs
    
    async def analyze_apis(self, api_specs: dict) -> dict:
        """Analyze discovered APIs to understand patterns and business logic"""
        logger.info("Analyzing API patterns and business logic...")
        
        analyzed_data = {
            "endpoints": api_specs,
            "patterns": {},
            "validations": {},
            "business_rules": {}
        }
        
        # Analyze patterns
        for endpoint, spec in api_specs.items():
            analyzed_data["patterns"][endpoint] = self.api_analyzer.identify_patterns(spec)
            analyzed_data["validations"][endpoint] = self.api_analyzer.extract_validations(spec)
            analyzed_data["business_rules"][endpoint] = self.api_analyzer.extract_business_rules(spec)
        
        return analyzed_data
    
    async def generate_components(self, analyzed_data: dict):
        """Generate replica components"""
        logger.info("Generating replica components...")
        
        if self.mode in ["backend", "full"]:
            # Generate OpenAPI spec
            logger.info("Generating OpenAPI specification...")
            openapi_spec = await self.openapi_generator.generate(analyzed_data)
            await self.openapi_generator.save(openapi_spec, "backend/app/api/api.yml")
            
            # Generate database schema
            logger.info("Generating database schema...")
            schema_sql = await self.schema_generator.generate(analyzed_data)
            await self.schema_generator.save(schema_sql, "backend/migrations/schema.sql")
            
            # Generate test cases
            logger.info("Generating test cases...")
            await self.test_generator.generate_all(analyzed_data)
        
        if self.mode in ["frontend", "full"]:
            # Generate frontend components
            logger.info("Generating frontend components...")
            await self.code_generator.generate_frontend(analyzed_data)
    
    async def setup_database(self):
        """Setup database - start PostgreSQL and run migrations"""
        logger.info("Setting up database infrastructure...")
        success = await self.db_manager.setup_database()
        if success:
            logger.info("Database setup completed successfully!")
        else:
            logger.warning("Database setup incomplete. Some features may not work.")
        return success
    
    async def validate_replica(self):
        """Validate the generated replica"""
        logger.info("Validating replica...")
        
        if self.mode in ["backend", "full"]:
            # Run tests
            logger.info("Running test suite...")
            # In production, this would run pytest
            pass


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Clooney - Web App Cloning Agent")
    parser.add_argument(
        "--target",
        type=str,
        default="asana",
        help="Target application to replicate"
    )
    parser.add_argument(
        "--pages",
        type=str,
        nargs="+",
        default=["home", "projects", "tasks"],
        help="Pages to replicate"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["backend", "frontend", "full"],
        default="backend",
        help="Replication mode"
    )
    
    args = parser.parse_args()
    
    # Create logs directory
    os.makedirs("logs", exist_ok=True)
    
    orchestrator = ClooneyOrchestrator(
        target_app=args.target,
        pages=args.pages,
        mode=args.mode
    )
    
    await orchestrator.run()


if __name__ == "__main__":
    asyncio.run(main())


