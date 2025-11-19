"""
OpenAPI Specification Generator
"""
import yaml
from typing import Dict, Any
from pathlib import Path
from loguru import logger


class OpenAPIGenerator:
    """Generates OpenAPI specification from analyzed API data"""
    
    def __init__(self):
        self.base_spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "Clooney API",
                "description": "Replicated API for Asana Home, Projects, and Tasks",
                "version": "1.0.0"
            },
            "servers": [
                {
                    "url": "http://localhost:8000",
                    "description": "Local development server"
                }
            ],
            "paths": {},
            "components": {
                "schemas": {}
            }
        }
    
    async def generate(self, analyzed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate OpenAPI specification"""
        logger.info("Generating OpenAPI specification...")
        
        spec = self.base_spec.copy()
        
        # Add paths
        for endpoint_key, endpoint_spec in analyzed_data["endpoints"].items():
            path = endpoint_spec["path"]
            method = endpoint_spec["method"].lower()
            
            if path not in spec["paths"]:
                spec["paths"][path] = {}
            
            spec["paths"][path][method] = self._convert_endpoint_to_openapi(endpoint_spec)
        
        # Add schemas
        spec["components"]["schemas"] = self._generate_schemas()
        
        return spec
    
    def _convert_endpoint_to_openapi(self, endpoint_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Convert endpoint specification to OpenAPI format"""
        openapi_endpoint = {
            "summary": endpoint_spec.get("description", ""),
            "operationId": endpoint_spec.get("path", "").replace("/", "_").replace("{", "").replace("}", "").replace("-", "_"),
            "tags": self._extract_tags(endpoint_spec.get("path", "")),
            "responses": {
                "200": {
                    "description": "Successful response",
                    "content": {
                        "application/json": {
                            "schema": endpoint_spec.get("response", {})
                        }
                    }
                }
            }
        }
        
        # Add query parameters
        if "query_params" in endpoint_spec:
            openapi_endpoint["parameters"] = []
            for param_name, param_details in endpoint_spec["query_params"].items():
                openapi_endpoint["parameters"].append({
                    "name": param_name,
                    "in": "query",
                    "required": param_details.get("required", False),
                    "schema": {
                        "type": self._convert_type(param_details.get("type", "string"))
                    },
                    "description": f"Filter by {param_name}"
                })
        
        # Add path parameters
        if "path_params" in endpoint_spec:
            if "parameters" not in openapi_endpoint:
                openapi_endpoint["parameters"] = []
            for param_name, param_details in endpoint_spec["path_params"].items():
                openapi_endpoint["parameters"].append({
                    "name": param_name,
                    "in": "path",
                    "required": True,
                    "schema": {
                        "type": self._convert_type(param_details.get("type", "string"))
                    }
                })
        
        # Add request body
        if "request_body" in endpoint_spec:
            openapi_endpoint["requestBody"] = endpoint_spec["request_body"]
        
        # Add error responses
        openapi_endpoint["responses"]["404"] = {
            "description": "Resource not found"
        }
        openapi_endpoint["responses"]["400"] = {
            "description": "Bad request"
        }
        
        return openapi_endpoint
    
    def _extract_tags(self, path: str) -> list:
        """Extract tags from path"""
        if "/home" in path:
            return ["home"]
        elif "/projects" in path:
            return ["projects"]
        elif "/tasks" in path:
            return ["tasks"]
        elif "/users" in path:
            return ["users"]
        elif "/workspaces" in path:
            return ["workspaces"]
        elif "/sections" in path:
            return ["sections"]
        return ["api"]
    
    def _convert_type(self, type_str: str) -> str:
        """Convert type string to OpenAPI type"""
        type_mapping = {
            "UUID": "string",
            "string": "string",
            "integer": "integer",
            "boolean": "boolean",
            "date": "string",
            "datetime": "string"
        }
        return type_mapping.get(type_str, "string")
    
    def _generate_schemas(self) -> Dict[str, Any]:
        """Generate component schemas"""
        return {
            "User": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "format": "uuid"},
                    "gid": {"type": "string"},
                    "name": {"type": "string"},
                    "email": {"type": "string", "format": "email"},
                    "photo": {"type": "string", "nullable": True},
                    "is_workspace_admin": {"type": "boolean"},
                    "is_active": {"type": "boolean"},
                    "created_at": {"type": "string", "format": "date-time"},
                    "updated_at": {"type": "string", "format": "date-time", "nullable": True}
                }
            },
            "Workspace": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "format": "uuid"},
                    "gid": {"type": "string"},
                    "name": {"type": "string"},
                    "description": {"type": "string", "nullable": True},
                    "is_organization": {"type": "boolean"},
                    "is_active": {"type": "boolean"},
                    "created_at": {"type": "string", "format": "date-time"},
                    "updated_at": {"type": "string", "format": "date-time", "nullable": True}
                }
            },
            "Project": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "format": "uuid"},
                    "gid": {"type": "string"},
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "color": {"type": "string", "nullable": True},
                    "default_view": {"type": "string", "enum": ["board", "list", "calendar", "timeline"]},
                    "archived": {"type": "boolean"},
                    "public": {"type": "boolean"},
                    "due_date": {"type": "string", "format": "date-time", "nullable": True},
                    "start_on": {"type": "string", "format": "date", "nullable": True},
                    "current_status": {"type": "string", "nullable": True},
                    "workspace_id": {"type": "string", "format": "uuid"},
                    "owner_id": {"type": "string", "format": "uuid", "nullable": True},
                    "created_at": {"type": "string", "format": "date-time"},
                    "updated_at": {"type": "string", "format": "date-time", "nullable": True}
                }
            },
            "Task": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "format": "uuid"},
                    "gid": {"type": "string"},
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "completed": {"type": "boolean"},
                    "completed_at": {"type": "string", "format": "date-time", "nullable": True},
                    "due_on": {"type": "string", "format": "date", "nullable": True},
                    "due_at": {"type": "string", "format": "date-time", "nullable": True},
                    "start_on": {"type": "string", "format": "date", "nullable": True},
                    "assignee_id": {"type": "string", "format": "uuid", "nullable": True},
                    "assignee_status": {"type": "string", "enum": ["upcoming", "later", "new", "today", "inbox"], "nullable": True},
                    "parent_id": {"type": "string", "format": "uuid", "nullable": True},
                    "project_id": {"type": "string", "format": "uuid", "nullable": True},
                    "section_id": {"type": "string", "format": "uuid", "nullable": True},
                    "workspace_id": {"type": "string", "format": "uuid"},
                    "priority": {"type": "string", "enum": ["high", "medium", "low"], "nullable": True},
                    "num_subtasks": {"type": "integer"},
                    "num_likes": {"type": "integer"},
                    "num_comments": {"type": "integer"},
                    "created_at": {"type": "string", "format": "date-time"},
                    "updated_at": {"type": "string", "format": "date-time", "nullable": True}
                }
            },
            "ProjectCreate": {
                "type": "object",
                "required": ["name", "workspace_id"],
                "properties": {
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "color": {"type": "string", "nullable": True},
                    "default_view": {"type": "string", "enum": ["board", "list", "calendar", "timeline"]},
                    "archived": {"type": "boolean"},
                    "public": {"type": "boolean"},
                    "workspace_id": {"type": "string", "format": "uuid"}
                }
            },
            "ProjectUpdate": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "color": {"type": "string", "nullable": True},
                    "default_view": {"type": "string", "enum": ["board", "list", "calendar", "timeline"]},
                    "archived": {"type": "boolean"},
                    "public": {"type": "boolean"}
                }
            },
            "TaskCreate": {
                "type": "object",
                "required": ["name", "workspace_id"],
                "properties": {
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "completed": {"type": "boolean"},
                    "due_on": {"type": "string", "format": "date", "nullable": True},
                    "workspace_id": {"type": "string", "format": "uuid"},
                    "project_id": {"type": "string", "format": "uuid", "nullable": True},
                    "assignee_id": {"type": "string", "format": "uuid", "nullable": True}
                }
            },
            "TaskUpdate": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "notes": {"type": "string", "nullable": True},
                    "completed": {"type": "boolean"},
                    "due_on": {"type": "string", "format": "date", "nullable": True},
                    "assignee_id": {"type": "string", "format": "uuid", "nullable": True},
                    "project_id": {"type": "string", "format": "uuid", "nullable": True}
                }
            }
        }
    
    async def save(self, spec: Dict[str, Any], file_path: str):
        """Save OpenAPI specification to file"""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w") as f:
            yaml.dump(spec, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"OpenAPI specification saved to {file_path}")


