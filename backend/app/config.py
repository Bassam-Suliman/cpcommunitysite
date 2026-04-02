"""
Application configuration settings.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./acpc.db")
SQLALCHEMY_ECHO = os.getenv("SQLALCHEMY_ECHO", False)

# Application Configuration
APP_TITLE = "Syrian Competitive Programming Community"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "A platform for competitive programmers to connect, track progress, and grow together."

# Server Configuration
SERVER_HOST = os.getenv("SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("SERVER_PORT", 8000))

# CORS Configuration
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
]

# JWT Configuration (to be discussed)
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
