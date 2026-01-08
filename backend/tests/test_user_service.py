"""
Tests for User Service
"""
import pytest
from fastapi.testclient import TestClient
from backend.services.user_service.main import app

client = TestClient(app)


class TestUserRegistration:
    """Test user registration endpoints"""

    def test_register_new_user(self):
        """Test successful user registration"""
        response = client.post(
            "/register",
            json={
                "email": "newuser@example.com",
                "password": "SecurePassword123!",
                "full_name": "Test User"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "Test User"
        assert "password" not in data

    def test_register_duplicate_email(self):
        """Test registration with existing email"""
        # First registration
        client.post(
            "/register",
            json={
                "email": "duplicate@example.com",
                "password": "Password123!"
            }
        )

        # Attempt duplicate
        response = client.post(
            "/register",
            json={
                "email": "duplicate@example.com",
                "password": "Password123!"
            }
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    def test_register_invalid_email(self):
        """Test registration with invalid email"""
        response = client.post(
            "/register",
            json={
                "email": "not-an-email",
                "password": "Password123!"
            }
        )
        assert response.status_code == 422  # Validation error


class TestUserLogin:
    """Test user login endpoints"""

    def test_login_success(self):
        """Test successful login"""
        # Register user first
        client.post(
            "/register",
            json={
                "email": "logintest@example.com",
                "password": "Password123!"
            }
        )

        # Login
        response = client.post(
            "/login",
            json={
                "email": "logintest@example.com",
                "password": "Password123!"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self):
        """Test login with incorrect password"""
        response = client.post(
            "/login",
            json={
                "email": "logintest@example.com",
                "password": "WrongPassword!"
            }
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self):
        """Test login with nonexistent user"""
        response = client.post(
            "/login",
            json={
                "email": "nonexistent@example.com",
                "password": "Password123!"
            }
        )
        assert response.status_code == 401


class TestUserProfile:
    """Test user profile endpoints"""

    @pytest.fixture
    def auth_headers(self):
        """Create authenticated user and return headers"""
        # Register
        client.post(
            "/register",
            json={
                "email": "profiletest@example.com",
                "password": "Password123!"
            }
        )

        # Login
        response = client.post(
            "/login",
            json={
                "email": "profiletest@example.com",
                "password": "Password123!"
            }
        )
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_get_profile(self, auth_headers):
        """Test getting user profile"""
        response = client.get("/profile", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "profiletest@example.com"

    def test_update_profile(self, auth_headers):
        """Test updating user profile"""
        response = client.put(
            "/profile",
            headers=auth_headers,
            json={"full_name": "Updated Name"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"


class TestHealthCheck:
    """Test health check endpoint"""

    def test_health_check(self):
        """Test service health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "user-service"
