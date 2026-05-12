import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.session import Base, get_db


TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)



def test_register_candidate():
    response = client.post("/api/v1/auth/register", json={
        "email": "candidate@test.com",
        "password": "test1234",
        "full_name": "Test Candidate",
        "role": "candidate"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "candidate@test.com"
    assert data["role"] == "candidate"


def test_register_duplicate_email():
    client.post("/api/v1/auth/register", json={
        "email": "duplicate@test.com",
        "password": "test1234",
        "full_name": "User 1",
        "role": "candidate"
    })
    response = client.post("/api/v1/auth/register", json={
        "email": "duplicate@test.com",
        "password": "test1234",
        "full_name": "User 2",
        "role": "candidate"
    })
    assert response.status_code == 400


def test_login():
    client.post("/api/v1/auth/register", json={
        "email": "login@test.com",
        "password": "test1234",
        "full_name": "Login User",
        "role": "candidate"
    })
    response = client.post("/api/v1/auth/login", json={
        "email": "login@test.com",
        "password": "test1234"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


def test_login_wrong_password():
    response = client.post("/api/v1/auth/login", json={
        "email": "login@test.com",
        "password": "wrongpass"
    })
    assert response.status_code == 401


def get_token(email="auth_test@test.com", role="candidate"):
    client.post("/api/v1/auth/register", json={
        "email": email,
        "password": "test1234",
        "full_name": "Test User",
        "role": role
    })
    res = client.post("/api/v1/auth/login", json={"email": email, "password": "test1234"})
    return res.json().get("access_token", "")


def test_create_resume():
    token = get_token("resume@test.com", "candidate")
    response = client.post("/api/v1/resumes/", json={
        "title": "My Resume",
        "summary": "Python developer",
        "skills": "Python, FastAPI"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    assert response.json()["title"] == "My Resume"


def test_list_resumes():
    token = get_token("listresume@test.com", "candidate")
    client.post("/api/v1/resumes/", json={"title": "Resume 1"},
                headers={"Authorization": f"Bearer {token}"})
    response = client.get("/api/v1/resumes/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)



def test_list_vacancies():
    response = client.get("/api/v1/vacancies/")
    assert response.status_code == 200
    assert "items" in response.json()


def test_candidate_cannot_create_vacancy():
    token = get_token("cantcreatevac@test.com", "candidate")
    response = client.post("/api/v1/vacancies/", json={
        "title": "Test Vacancy",
        "description": "Test description for vacancy"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403



def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
