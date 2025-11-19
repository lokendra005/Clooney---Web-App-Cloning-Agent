"""
Test Case Generator - Generates exhaustive test cases for API endpoints
"""
from typing import Dict, Any, List
from pathlib import Path
from loguru import logger
import json


class TestGenerator:
    """Generates exhaustive test cases for API endpoints"""
    
    def __init__(self):
        self.test_cases = []
    
    async def generate_all(self, analyzed_data: Dict[str, Any]):
        """Generate all test cases"""
        logger.info("Generating exhaustive test cases...")
        
        for endpoint_key, endpoint_spec in analyzed_data["endpoints"].items():
            test_cases = self.generate_test_cases(endpoint_key, endpoint_spec, analyzed_data)
            self.test_cases.extend(test_cases)
        
        # Save test cases
        await self.save_test_cases()
    
    def generate_test_cases(self, endpoint_key: str, endpoint_spec: Dict[str, Any], analyzed_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate test cases for a specific endpoint"""
        test_cases = []
        method = endpoint_spec.get("method", "")
        path = endpoint_spec.get("path", "")
        
        # Generate test cases based on endpoint type
        if method == "GET":
            test_cases.extend(self._generate_get_tests(endpoint_key, endpoint_spec))
        elif method == "POST":
            test_cases.extend(self._generate_post_tests(endpoint_key, endpoint_spec))
        elif method == "PUT":
            test_cases.extend(self._generate_put_tests(endpoint_key, endpoint_spec))
        elif method == "DELETE":
            test_cases.extend(self._generate_delete_tests(endpoint_key, endpoint_spec))
        
        return test_cases
    
    def _generate_get_tests(self, endpoint_key: str, endpoint_spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate GET endpoint test cases"""
        test_cases = []
        path = endpoint_spec.get("path", "")
        
        # Basic success test
        test_cases.append({
            "name": f"{endpoint_key} - Success",
            "method": "GET",
            "path": path,
            "query_params": {},
            "expected_status": 200,
            "expected_response_schema": endpoint_spec.get("response", {})
        })
        
        # Test query parameters if they exist
        if "query_params" in endpoint_spec:
            for param_name, param_details in endpoint_spec["query_params"].items():
                param_type = param_details.get("type", "string")
                
                # Test valid values
                test_cases.extend(self._generate_param_tests(
                    endpoint_key, path, param_name, param_type, "valid"
                ))
                
                # Test invalid values
                test_cases.extend(self._generate_param_tests(
                    endpoint_key, path, param_name, param_type, "invalid"
                ))
        
        # Test path parameters
        if "path_params" in endpoint_spec:
            for param_name, param_details in endpoint_spec["path_params"].items():
                # Test invalid UUID
                test_cases.append({
                    "name": f"{endpoint_key} - Invalid {param_name}",
                    "method": "GET",
                    "path": path.replace(f"{{{param_name}}}", "invalid-uuid"),
                    "expected_status": 422,
                    "description": f"Test with invalid {param_name} format"
                })
                
                # Test non-existent UUID
                test_cases.append({
                    "name": f"{endpoint_key} - Non-existent {param_name}",
                    "method": "GET",
                    "path": path.replace(f"{{{param_name}}}", "00000000-0000-0000-0000-000000000000"),
                    "expected_status": 404,
                    "description": f"Test with non-existent {param_name}"
                })
        
        # Test pagination if applicable
        if "query_params" in endpoint_spec and ("limit" in endpoint_spec["query_params"] or "offset" in endpoint_spec["query_params"]):
            test_cases.extend(self._generate_pagination_tests(endpoint_key, path))
        
        return test_cases
    
    def _generate_post_tests(self, endpoint_key: str, endpoint_spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate POST endpoint test cases"""
        test_cases = []
        path = endpoint_spec.get("path", "")
        
        # Basic success test
        test_cases.append({
            "name": f"{endpoint_key} - Success",
            "method": "POST",
            "path": path,
            "request_body": self._generate_valid_body(endpoint_spec),
            "expected_status": 201,
            "description": "Test successful creation"
        })
        
        # Test missing required fields
        if "request_body" in endpoint_spec:
            schema = endpoint_spec["request_body"].get("content", {}).get("application/json", {}).get("schema", {})
            if "$ref" in schema:
                # Extract required fields from schema reference
                required_fields = self._extract_required_fields(schema["$ref"])
                for field in required_fields:
                    test_cases.append({
                        "name": f"{endpoint_key} - Missing required field: {field}",
                        "method": "POST",
                        "path": path,
                        "request_body": self._generate_valid_body(endpoint_spec, exclude=[field]),
                        "expected_status": 422,
                        "description": f"Test with missing required field: {field}"
                    })
        
        # Test invalid field values
        test_cases.extend(self._generate_invalid_body_tests(endpoint_key, path, endpoint_spec))
        
        # Test empty body
        test_cases.append({
            "name": f"{endpoint_key} - Empty body",
            "method": "POST",
            "path": path,
            "request_body": {},
            "expected_status": 422,
            "description": "Test with empty request body"
        })
        
        return test_cases
    
    def _generate_put_tests(self, endpoint_key: str, endpoint_spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate PUT endpoint test cases"""
        test_cases = []
        path = endpoint_spec.get("path", "")
        
        # Basic success test
        test_cases.append({
            "name": f"{endpoint_key} - Success",
            "method": "PUT",
            "path": path,
            "request_body": self._generate_valid_body(endpoint_spec, update=True),
            "expected_status": 200,
            "description": "Test successful update"
        })
        
        # Test invalid path parameter
        if "path_params" in endpoint_spec:
            for param_name in endpoint_spec["path_params"].keys():
                test_cases.append({
                    "name": f"{endpoint_key} - Invalid {param_name}",
                    "method": "PUT",
                    "path": path.replace(f"{{{param_name}}}", "invalid-uuid"),
                    "request_body": {},
                    "expected_status": 422,
                    "description": f"Test with invalid {param_name}"
                })
        
        # Test invalid body values
        test_cases.extend(self._generate_invalid_body_tests(endpoint_key, path, endpoint_spec, method="PUT"))
        
        return test_cases
    
    def _generate_delete_tests(self, endpoint_key: str, endpoint_spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate DELETE endpoint test cases"""
        test_cases = []
        path = endpoint_spec.get("path", "")
        
        # Basic success test
        test_cases.append({
            "name": f"{endpoint_key} - Success",
            "method": "DELETE",
            "path": path,
            "expected_status": 204,
            "description": "Test successful deletion"
        })
        
        # Test invalid path parameter
        if "path_params" in endpoint_spec:
            for param_name in endpoint_spec["path_params"].keys():
                test_cases.append({
                    "name": f"{endpoint_key} - Invalid {param_name}",
                    "method": "DELETE",
                    "path": path.replace(f"{{{param_name}}}", "invalid-uuid"),
                    "expected_status": 422,
                    "description": f"Test with invalid {param_name}"
                })
                
                test_cases.append({
                    "name": f"{endpoint_key} - Non-existent {param_name}",
                    "method": "DELETE",
                    "path": path.replace(f"{{{param_name}}}", "00000000-0000-0000-0000-000000000000"),
                    "expected_status": 404,
                    "description": f"Test deletion of non-existent resource"
                })
        
        return test_cases
    
    def _generate_param_tests(self, endpoint_key: str, path: str, param_name: str, param_type: str, test_type: str) -> List[Dict[str, Any]]:
        """Generate parameter test cases"""
        test_cases = []
        
        if test_type == "valid":
            if param_type == "UUID":
                test_cases.append({
                    "name": f"{endpoint_key} - Valid {param_name}",
                    "method": "GET",
                    "path": path,
                    "query_params": {param_name: "550e8400-e29b-41d4-a716-446655440000"},
                    "expected_status": 200,
                    "description": f"Test with valid {param_name}"
                })
            elif param_type == "boolean":
                test_cases.append({
                    "name": f"{endpoint_key} - {param_name}=true",
                    "method": "GET",
                    "path": path,
                    "query_params": {param_name: True},
                    "expected_status": 200
                })
                test_cases.append({
                    "name": f"{endpoint_key} - {param_name}=false",
                    "method": "GET",
                    "path": path,
                    "query_params": {param_name: False},
                    "expected_status": 200
                })
            elif param_type == "integer":
                test_cases.append({
                    "name": f"{endpoint_key} - Valid {param_name}",
                    "method": "GET",
                    "path": path,
                    "query_params": {param_name: 10},
                    "expected_status": 200
                })
        
        elif test_type == "invalid":
            if param_type == "UUID":
                test_cases.extend([
                    {
                        "name": f"{endpoint_key} - Invalid {param_name} format",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: "not-a-uuid"},
                        "expected_status": 422,
                        "description": f"Test with invalid {param_name} format"
                    },
                    {
                        "name": f"{endpoint_key} - Empty {param_name}",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: ""},
                        "expected_status": 422
                    }
                ])
            elif param_type == "integer":
                test_cases.extend([
                    {
                        "name": f"{endpoint_key} - Negative {param_name}",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: -1},
                        "expected_status": 422
                    },
                    {
                        "name": f"{endpoint_key} - Zero {param_name}",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: 0},
                        "expected_status": 422
                    },
                    {
                        "name": f"{endpoint_key} - Very large {param_name}",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: 999999999},
                        "expected_status": 422
                    },
                    {
                        "name": f"{endpoint_key} - String {param_name}",
                        "method": "GET",
                        "path": path,
                        "query_params": {param_name: "not-a-number"},
                        "expected_status": 422
                    }
                ])
            elif param_type == "boolean":
                test_cases.append({
                    "name": f"{endpoint_key} - Invalid {param_name}",
                    "method": "GET",
                    "path": path,
                    "query_params": {param_name: "not-boolean"},
                    "expected_status": 422
                })
        
        return test_cases
    
    def _generate_pagination_tests(self, endpoint_key: str, path: str) -> List[Dict[str, Any]]:
        """Generate pagination test cases"""
        return [
            {
                "name": f"{endpoint_key} - Pagination: limit=1",
                "method": "GET",
                "path": path,
                "query_params": {"limit": 1},
                "expected_status": 200,
                "description": "Test pagination with limit=1"
            },
            {
                "name": f"{endpoint_key} - Pagination: limit=100",
                "method": "GET",
                "path": path,
                "query_params": {"limit": 100},
                "expected_status": 200
            },
            {
                "name": f"{endpoint_key} - Pagination: limit exceeds max",
                "method": "GET",
                "path": path,
                "query_params": {"limit": 1000},
                "expected_status": 422,
                "description": "Test limit exceeding maximum allowed"
            },
            {
                "name": f"{endpoint_key} - Pagination: offset=10",
                "method": "GET",
                "path": path,
                "query_params": {"offset": 10},
                "expected_status": 200
            },
            {
                "name": f"{endpoint_key} - Pagination: negative offset",
                "method": "GET",
                "path": path,
                "query_params": {"offset": -1},
                "expected_status": 422
            }
        ]
    
    def _generate_valid_body(self, endpoint_spec: Dict[str, Any], exclude: List[str] = None, update: bool = False) -> Dict[str, Any]:
        """Generate valid request body"""
        exclude = exclude or []
        
        # This is a simplified version - in production, would use actual schema
        if "projects" in endpoint_spec.get("path", ""):
            body = {
                "name": "Test Project",
                "workspace_id": "550e8400-e29b-41d4-a716-446655440000"
            }
            if update:
                body = {"name": "Updated Project"}
        elif "tasks" in endpoint_spec.get("path", ""):
            body = {
                "name": "Test Task",
                "workspace_id": "550e8400-e29b-41d4-a716-446655440000"
            }
            if update:
                body = {"name": "Updated Task"}
        else:
            body = {}
        
        for field in exclude:
            body.pop(field, None)
        
        return body
    
    def _generate_invalid_body_tests(self, endpoint_key: str, path: str, endpoint_spec: Dict[str, Any], method: str = "POST") -> List[Dict[str, Any]]:
        """Generate invalid body test cases"""
        test_cases = []
        
        # Test with null values
        test_cases.append({
            "name": f"{endpoint_key} - Null values",
            "method": method,
            "path": path,
            "request_body": {"name": None},
            "expected_status": 422,
            "description": "Test with null values"
        })
        
        # Test with empty strings
        test_cases.append({
            "name": f"{endpoint_key} - Empty string",
            "method": method,
            "path": path,
            "request_body": {"name": ""},
            "expected_status": 422,
            "description": "Test with empty string"
        })
        
        # Test with very long strings
        test_cases.append({
            "name": f"{endpoint_key} - Very long string",
            "method": method,
            "path": path,
            "request_body": {"name": "a" * 10000},
            "expected_status": 422,
            "description": "Test with very long string"
        })
        
        # Test with special characters
        test_cases.append({
            "name": f"{endpoint_key} - Special characters",
            "method": method,
            "path": path,
            "request_body": {"name": "<script>alert('xss')</script>"},
            "expected_status": 200,  # Should sanitize, not reject
            "description": "Test with special characters"
        })
        
        # Test with wrong data types
        test_cases.append({
            "name": f"{endpoint_key} - Wrong data type",
            "method": method,
            "path": path,
            "request_body": {"name": 12345},
            "expected_status": 422,
            "description": "Test with wrong data type"
        })
        
        return test_cases
    
    def _extract_required_fields(self, schema_ref: str) -> List[str]:
        """Extract required fields from schema reference"""
        # Simplified - in production would parse actual schema
        if "ProjectCreate" in schema_ref:
            return ["name", "workspace_id"]
        elif "TaskCreate" in schema_ref:
            return ["name", "workspace_id"]
        return []
    
    async def save_test_cases(self):
        """Save test cases to file"""
        test_file = Path("backend/tests/test_api_exhaustive.py")
        test_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Generate pytest test file
        test_content = self._generate_pytest_file()
        
        with open(test_file, "w") as f:
            f.write(test_content)
        
        logger.info(f"Test cases saved to {test_file}")
    
    def _generate_pytest_file(self) -> str:
        """Generate pytest test file"""
        return '''"""
Exhaustive API test cases - Generated by Clooney Agent
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestUsersAPI:
    """Test cases for Users API"""
    
    def test_get_users_success(self):
        """Test GET /api/v1/users - Success"""
        response = client.get("/api/v1/users")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_users_with_pagination(self):
        """Test GET /api/v1/users with pagination"""
        response = client.get("/api/v1/users?limit=10&offset=0")
        assert response.status_code == 200
    
    def test_get_users_invalid_limit(self):
        """Test GET /api/v1/users with invalid limit"""
        response = client.get("/api/v1/users?limit=-1")
        assert response.status_code == 422
    
    def test_get_user_by_id_success(self):
        """Test GET /api/v1/users/{user_id} - Success"""
        # First create a user
        user_data = {
            "name": "Test User",
            "email": "test@example.com"
        }
        create_response = client.post("/api/v1/users", json=user_data)
        user_id = create_response.json()["id"]
        
        # Then get it
        response = client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 200
        assert response.json()["id"] == user_id
    
    def test_get_user_invalid_id(self):
        """Test GET /api/v1/users/{user_id} with invalid ID"""
        response = client.get("/api/v1/users/invalid-uuid")
        assert response.status_code == 422
    
    def test_get_user_not_found(self):
        """Test GET /api/v1/users/{user_id} with non-existent ID"""
        response = client.get("/api/v1/users/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
    
    def test_create_user_success(self):
        """Test POST /api/v1/users - Success"""
        user_data = {
            "name": "New User",
            "email": "newuser@example.com"
        }
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 201
        assert response.json()["name"] == user_data["name"]
    
    def test_create_user_missing_name(self):
        """Test POST /api/v1/users with missing name"""
        user_data = {"email": "test@example.com"}
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 422
    
    def test_create_user_missing_email(self):
        """Test POST /api/v1/users with missing email"""
        user_data = {"name": "Test User"}
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 422
    
    def test_create_user_empty_name(self):
        """Test POST /api/v1/users with empty name"""
        user_data = {"name": "", "email": "test@example.com"}
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 422
    
    def test_create_user_invalid_email(self):
        """Test POST /api/v1/users with invalid email"""
        user_data = {"name": "Test User", "email": "not-an-email"}
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 422
    
    def test_create_user_duplicate_email(self):
        """Test POST /api/v1/users with duplicate email"""
        user_data = {
            "name": "User 1",
            "email": "duplicate@example.com"
        }
        client.post("/api/v1/users", json=user_data)
        
        user_data2 = {
            "name": "User 2",
            "email": "duplicate@example.com"
        }
        response = client.post("/api/v1/users", json=user_data2)
        assert response.status_code == 400
    
    def test_create_user_very_long_name(self):
        """Test POST /api/v1/users with very long name"""
        user_data = {
            "name": "a" * 10000,
            "email": "test@example.com"
        }
        response = client.post("/api/v1/users", json=user_data)
        assert response.status_code == 422
    
    def test_update_user_success(self):
        """Test PUT /api/v1/users/{user_id} - Success"""
        # Create user first
        user_data = {
            "name": "Original Name",
            "email": "update@example.com"
        }
        create_response = client.post("/api/v1/users", json=user_data)
        user_id = create_response.json()["id"]
        
        # Update user
        update_data = {"name": "Updated Name"}
        response = client.put(f"/api/v1/users/{user_id}", json=update_data)
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"
    
    def test_update_user_not_found(self):
        """Test PUT /api/v1/users/{user_id} with non-existent ID"""
        update_data = {"name": "Updated Name"}
        response = client.put("/api/v1/users/00000000-0000-0000-0000-000000000000", json=update_data)
        assert response.status_code == 404


class TestProjectsAPI:
    """Test cases for Projects API"""
    
    def test_get_projects_success(self):
        """Test GET /api/v1/projects - Success"""
        response = client.get("/api/v1/projects")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_projects_with_workspace_filter(self):
        """Test GET /api/v1/projects with workspace filter"""
        # Create workspace first
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        response = client.get(f"/api/v1/projects?workspace={workspace_id}")
        assert response.status_code == 200
    
    def test_get_projects_with_archived_filter(self):
        """Test GET /api/v1/projects with archived filter"""
        response = client.get("/api/v1/projects?archived=false")
        assert response.status_code == 200
    
    def test_get_projects_invalid_workspace_uuid(self):
        """Test GET /api/v1/projects with invalid workspace UUID"""
        response = client.get("/api/v1/projects?workspace=invalid-uuid")
        assert response.status_code == 422
    
    def test_create_project_success(self):
        """Test POST /api/v1/projects - Success"""
        # Create workspace first
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        project_data = {
            "name": "Test Project",
            "workspace_id": str(workspace_id)
        }
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 201
        assert response.json()["name"] == project_data["name"]
    
    def test_create_project_missing_name(self):
        """Test POST /api/v1/projects with missing name"""
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        project_data = {"workspace_id": str(workspace_id)}
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 422
    
    def test_create_project_missing_workspace_id(self):
        """Test POST /api/v1/projects with missing workspace_id"""
        project_data = {"name": "Test Project"}
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 422
    
    def test_create_project_invalid_workspace_id(self):
        """Test POST /api/v1/projects with invalid workspace_id"""
        project_data = {
            "name": "Test Project",
            "workspace_id": "00000000-0000-0000-0000-000000000000"
        }
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 404
    
    def test_create_project_invalid_default_view(self):
        """Test POST /api/v1/projects with invalid default_view"""
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        project_data = {
            "name": "Test Project",
            "workspace_id": str(workspace_id),
            "default_view": "invalid-view"
        }
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 422


class TestTasksAPI:
    """Test cases for Tasks API"""
    
    def test_get_tasks_success(self):
        """Test GET /api/v1/tasks - Success"""
        response = client.get("/api/v1/tasks")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_tasks_with_filters(self):
        """Test GET /api/v1/tasks with multiple filters"""
        response = client.get("/api/v1/tasks?completed=false&limit=10")
        assert response.status_code == 200
    
    def test_create_task_success(self):
        """Test POST /api/v1/tasks - Success"""
        # Create workspace first
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        task_data = {
            "name": "Test Task",
            "workspace_id": str(workspace_id)
        }
        response = client.post("/api/v1/tasks", json=task_data)
        assert response.status_code == 201
        assert response.json()["name"] == task_data["name"]
    
    def test_create_task_missing_name(self):
        """Test POST /api/v1/tasks with missing name"""
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        task_data = {"workspace_id": str(workspace_id)}
        response = client.post("/api/v1/tasks", json=task_data)
        assert response.status_code == 422
    
    def test_create_task_empty_name(self):
        """Test POST /api/v1/tasks with empty name"""
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        task_data = {
            "name": "",
            "workspace_id": str(workspace_id)
        }
        response = client.post("/api/v1/tasks", json=task_data)
        assert response.status_code == 422
    
    def test_create_task_very_long_name(self):
        """Test POST /api/v1/tasks with very long name"""
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        task_data = {
            "name": "a" * 10000,
            "workspace_id": str(workspace_id)
        }
        response = client.post("/api/v1/tasks", json=task_data)
        assert response.status_code == 422
    
    def test_update_task_completion(self):
        """Test PUT /api/v1/tasks/{task_id} - Mark as completed"""
        # Create workspace and task first
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        task_data = {
            "name": "Test Task",
            "workspace_id": str(workspace_id)
        }
        create_response = client.post("/api/v1/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Update to completed
        update_data = {"completed": True}
        response = client.put(f"/api/v1/tasks/{task_id}", json=update_data)
        assert response.status_code == 200
        assert response.json()["completed"] == True
        assert response.json()["completed_at"] is not None


class TestHomeAPI:
    """Test cases for Home/Dashboard API"""
    
    def test_get_home_dashboard_success(self):
        """Test GET /api/v1/home - Success"""
        response = client.get("/api/v1/home")
        assert response.status_code == 200
        data = response.json()
        assert "my_tasks" in data
        assert "upcoming_tasks" in data
        assert "today_tasks" in data
        assert "overdue_tasks" in data
        assert "recent_projects" in data
        assert "workspace_count" in data
        assert "project_count" in data
        assert "task_count" in data
    
    def test_get_home_with_workspace_filter(self):
        """Test GET /api/v1/home with workspace filter"""
        # Create workspace first
        workspace_data = {"name": "Test Workspace"}
        workspace_response = client.post("/api/v1/workspaces", json=workspace_data)
        workspace_id = workspace_response.json()["id"]
        
        response = client.get(f"/api/v1/home?workspace={workspace_id}")
        assert response.status_code == 200
'''

