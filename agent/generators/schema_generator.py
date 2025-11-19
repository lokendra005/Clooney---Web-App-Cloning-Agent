"""
Database Schema Generator
"""
from typing import Dict, Any
from pathlib import Path
from loguru import logger


class SchemaGenerator:
    """Generates database schema SQL from analyzed API data"""
    
    async def generate(self, analyzed_data: Dict[str, Any]) -> str:
        """Generate database schema SQL"""
        logger.info("Generating database schema...")
        
        # Generate schema based on API resources
        schema_sql = self._generate_base_schema()
        
        return schema_sql
    
    def _generate_base_schema(self) -> str:
        """Generate base database schema"""
        return """
-- Clooney Database Schema
-- Generated for Asana replication

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Workspaces table
CREATE TABLE IF NOT EXISTS workspaces (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gid VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    is_organization BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT workspaces_gid_unique UNIQUE (gid)
);

CREATE INDEX IF NOT EXISTS idx_workspaces_gid ON workspaces(gid);
CREATE INDEX IF NOT EXISTS idx_workspaces_is_active ON workspaces(is_active);

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gid VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    photo TEXT,
    is_workspace_admin BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT users_gid_unique UNIQUE (gid),
    CONSTRAINT users_email_unique UNIQUE (email)
);

CREATE INDEX IF NOT EXISTS idx_users_gid ON users(gid);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- Projects table
CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gid VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    notes TEXT,
    color VARCHAR(50),
    default_view VARCHAR(50) DEFAULT 'board',
    archived BOOLEAN DEFAULT FALSE,
    public BOOLEAN DEFAULT FALSE,
    due_date TIMESTAMP WITH TIME ZONE,
    start_on DATE,
    current_status TEXT,
    current_status_update JSONB,
    owner_id UUID REFERENCES users(id),
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT projects_gid_unique UNIQUE (gid),
    CONSTRAINT projects_default_view_check CHECK (default_view IN ('board', 'list', 'calendar', 'timeline'))
);

CREATE INDEX IF NOT EXISTS idx_projects_gid ON projects(gid);
CREATE INDEX IF NOT EXISTS idx_projects_workspace_id ON projects(workspace_id);
CREATE INDEX IF NOT EXISTS idx_projects_owner_id ON projects(owner_id);
CREATE INDEX IF NOT EXISTS idx_projects_archived ON projects(archived);

-- Sections table (for project sections/columns)
CREATE TABLE IF NOT EXISTS sections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gid VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    position INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT sections_gid_unique UNIQUE (gid)
);

CREATE INDEX IF NOT EXISTS idx_sections_gid ON sections(gid);
CREATE INDEX IF NOT EXISTS idx_sections_project_id ON sections(project_id);
CREATE INDEX IF NOT EXISTS idx_sections_position ON sections(position);

-- Tasks table
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    gid VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(500) NOT NULL,
    notes TEXT,
    completed BOOLEAN DEFAULT FALSE,
    completed_at TIMESTAMP WITH TIME ZONE,
    due_on DATE,
    due_at TIMESTAMP WITH TIME ZONE,
    start_on DATE,
    assignee_id UUID REFERENCES users(id),
    assignee_status VARCHAR(50),
    completed_by_id UUID REFERENCES users(id),
    parent_id UUID REFERENCES tasks(id),
    project_id UUID REFERENCES projects(id),
    section_id UUID REFERENCES sections(id),
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    num_subtasks INTEGER DEFAULT 0,
    num_likes INTEGER DEFAULT 0,
    num_comments INTEGER DEFAULT 0,
    priority VARCHAR(50),
    tags JSONB,
    custom_fields JSONB,
    followers JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT tasks_gid_unique UNIQUE (gid),
    CONSTRAINT tasks_assignee_status_check CHECK (assignee_status IN ('upcoming', 'later', 'new', 'today', 'inbox') OR assignee_status IS NULL),
    CONSTRAINT tasks_priority_check CHECK (priority IN ('high', 'medium', 'low') OR priority IS NULL)
);

CREATE INDEX IF NOT EXISTS idx_tasks_gid ON tasks(gid);
CREATE INDEX IF NOT EXISTS idx_tasks_workspace_id ON tasks(workspace_id);
CREATE INDEX IF NOT EXISTS idx_tasks_project_id ON tasks(project_id);
CREATE INDEX IF NOT EXISTS idx_tasks_section_id ON tasks(section_id);
CREATE INDEX IF NOT EXISTS idx_tasks_assignee_id ON tasks(assignee_id);
CREATE INDEX IF NOT EXISTS idx_tasks_parent_id ON tasks(parent_id);
CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(completed);
CREATE INDEX IF NOT EXISTS idx_tasks_due_on ON tasks(due_on);
CREATE INDEX IF NOT EXISTS idx_tasks_assignee_status ON tasks(assignee_status);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers to automatically update updated_at
CREATE TRIGGER update_workspaces_updated_at BEFORE UPDATE ON workspaces
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_projects_updated_at BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sections_updated_at BEFORE UPDATE ON sections
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
"""
    
    async def save(self, schema_sql: str, file_path: str):
        """Save schema SQL to file"""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w") as f:
            f.write(schema_sql)
        
        logger.info(f"Database schema saved to {file_path}")


