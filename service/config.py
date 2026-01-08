"""
Global Configuration for Application
"""
import os


# Get configuration from environment
DATABASE_URI = os.getenv("DATABASE_URI")

# Prefer lightweight SQLite locally; build Postgres URI only when provided
if not DATABASE_URI:
    DATABASE_USER = os.getenv("DATABASE_USER")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD")
    DATABASE_NAME = os.getenv("DATABASE_NAME")
    DATABASE_HOST = os.getenv("DATABASE_HOST")
    if DATABASE_USER or DATABASE_PASSWORD or DATABASE_NAME or DATABASE_HOST:
        DATABASE_USER = DATABASE_USER or "postgres"
        DATABASE_PASSWORD = DATABASE_PASSWORD or "postgres"
        DATABASE_NAME = DATABASE_NAME or "postgres"
        DATABASE_HOST = DATABASE_HOST or "localhost"
        DATABASE_URI = f"postgresql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:5432/{DATABASE_NAME}"
    else:
        DATABASE_URI = os.getenv("SQLITE_URI", "sqlite:///accounts.db")

# Configure SQLAlchemy
SQLALCHEMY_DATABASE_URI = DATABASE_URI
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Secret for session management
SECRET_KEY = os.getenv("SECRET_KEY", "s3cr3t-key-shhhh")
