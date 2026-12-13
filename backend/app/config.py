"""Application settings, read from environment variables with safe local defaults."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-secret-change-me-in-production-0123456789")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
# Comma-separated e-mails that are given the admin role when they register.
ADMIN_EMAILS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@tickets.dev").split(",") if e.strip()}
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
# bcrypt work factor; tests lower it to keep the suite fast.
BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "12"))
