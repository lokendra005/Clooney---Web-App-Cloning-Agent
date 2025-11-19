"""
Database Manager - Automates PostgreSQL setup and migrations
"""
import subprocess
import time
import os
import sys
from pathlib import Path
from typing import Optional
from loguru import logger

# Add backend directory to path for imports
backend_path = Path(__file__).parent.parent.parent / "backend"
sys.path.insert(0, str(backend_path))

try:
    from app.core.config import settings
except ImportError:
    # Fallback if app module not available
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    class Settings:
        DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/clooney_db")
    
    settings = Settings()


class DatabaseManager:
    """Manages database setup and migrations"""
    
    def __init__(self):
        self.docker_available = self._check_docker()
        self.postgres_running = False
    
    def _check_docker(self) -> bool:
        """Check if Docker is available"""
        try:
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def _check_docker_compose(self) -> bool:
        """Check if docker-compose is available"""
        try:
            result = subprocess.run(
                ["docker-compose", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def _parse_database_url(self) -> dict:
        """Parse DATABASE_URL into components"""
        try:
            # Format: postgresql://user:password@host:port/database
            url = settings.DATABASE_URL.replace("postgresql://", "")
            if "@" in url:
                auth, rest = url.split("@", 1)
                user, password = auth.split(":", 1) if ":" in auth else (auth, "")
            else:
                user, password = "postgres", "postgres"
                rest = url
            
            if "/" in rest:
                host_port, database = rest.split("/", 1)
            else:
                host_port, database = rest, "postgres"
            
            if ":" in host_port:
                host, port = host_port.split(":", 1)
                port = int(port)
            else:
                host, port = host_port, 5432
            
            return {
                "host": host,
                "port": port,
                "user": user,
                "password": password,
                "database": database
            }
        except Exception as e:
            logger.warning(f"Error parsing DATABASE_URL: {e}")
            return {
                "host": "localhost",
                "port": 5432,
                "user": "postgres",
                "password": "postgres",
                "database": "postgres"
            }
    
    def _check_postgres_running(self) -> bool:
        """Check if PostgreSQL is already running"""
        try:
            import psycopg2
            db_config = self._parse_database_url()
            conn = psycopg2.connect(
                host=db_config["host"],
                port=db_config["port"],
                user=db_config["user"],
                password=db_config["password"],
                database="postgres",
                connect_timeout=2
            )
            conn.close()
            return True
        except Exception:
            return False
    
    async def setup_database(self) -> bool:
        """Setup database - start PostgreSQL and run migrations"""
        logger.info("Setting up database...")
        
        # Check if PostgreSQL is already running
        if self._check_postgres_running():
            logger.info("PostgreSQL is already running")
            self.postgres_running = True
            await self.run_migrations()
            return True
        
        # Try to start PostgreSQL with Docker
        if self.docker_available and self._check_docker_compose():
            logger.info("Starting PostgreSQL with Docker...")
            if await self._start_postgres_docker():
                self.postgres_running = True
                await self.run_migrations()
                return True
        
        # Fallback: Check if PostgreSQL is installed locally
        logger.warning("Docker not available. Checking for local PostgreSQL...")
        if await self._check_local_postgres():
            logger.info("Local PostgreSQL found. Please ensure it's running.")
            logger.info("You can start it manually or install Docker to automate this.")
            return False
        
        logger.error("Could not set up database automatically.")
        logger.info("Options:")
        logger.info("1. Install Docker and docker-compose")
        logger.info("2. Install PostgreSQL locally and ensure it's running")
        logger.info("3. The agent will continue but database operations will fail")
        return False
    
    async def _start_postgres_docker(self) -> bool:
        """Start PostgreSQL using docker-compose"""
        try:
            project_root = Path(__file__).parent.parent.parent
            
            # Start PostgreSQL container
            logger.info("Starting PostgreSQL container...")
            result = subprocess.run(
                ["docker-compose", "up", "-d", "postgres"],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                logger.error(f"Failed to start PostgreSQL: {result.stderr}")
                return False
            
            # Wait for PostgreSQL to be ready
            logger.info("Waiting for PostgreSQL to be ready...")
            max_attempts = 30
            for attempt in range(max_attempts):
                if self._check_postgres_running():
                    logger.info("PostgreSQL is ready!")
                    # Create database if it doesn't exist
                    await self.create_database_if_not_exists()
                    return True
                time.sleep(1)
                if attempt % 5 == 0:
                    logger.info(f"Waiting... ({attempt}/{max_attempts})")
            
            logger.error("PostgreSQL did not become ready in time")
            return False
            
        except subprocess.TimeoutExpired:
            logger.error("Timeout while starting PostgreSQL")
            return False
        except Exception as e:
            logger.error(f"Error starting PostgreSQL: {e}")
            return False
    
    async def _check_local_postgres(self) -> bool:
        """Check if PostgreSQL is installed locally"""
        try:
            result = subprocess.run(
                ["which", "psql"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
    
    async def run_migrations(self) -> bool:
        """Run database migrations"""
        logger.info("Running database migrations...")
        
        try:
            project_root = Path(__file__).parent.parent.parent
            backend_dir = project_root / "backend"
            
            # Check if migrations directory exists
            migrations_dir = backend_dir / "migrations"
            if not migrations_dir.exists():
                logger.warning("Migrations directory not found")
                return False
            
            # Run alembic upgrade
            result = subprocess.run(
                ["alembic", "upgrade", "head"],
                cwd=backend_dir,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                logger.info("Migrations completed successfully!")
                return True
            else:
                logger.error(f"Migration failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Timeout while running migrations")
            return False
        except Exception as e:
            logger.error(f"Error running migrations: {e}")
            return False
    
    async def create_database_if_not_exists(self) -> bool:
        """Create database if it doesn't exist"""
        try:
            import psycopg2
            from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
            
            db_config = self._parse_database_url()
            db_name = db_config["database"]
            
            # Connect to postgres database to create target database
            conn = psycopg2.connect(
                host=db_config["host"],
                port=db_config["port"],
                user=db_config["user"],
                password=db_config["password"],
                database="postgres",
                connect_timeout=5
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            # Check if database exists
            cursor.execute(
                f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"
            )
            exists = cursor.fetchone()
            
            if not exists:
                logger.info(f"Creating database '{db_name}'...")
                cursor.execute(f"CREATE DATABASE {db_name}")
                logger.info("Database created successfully!")
            else:
                logger.info(f"Database '{db_name}' already exists")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Error creating database: {e}")
            return False

