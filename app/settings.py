
import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///data.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    SERVER_NAME = os.getenv("SERVER_NAME", None)
    PREFERRED_URL_SCHEME = os.getenv("PREFERRED_URL_SCHEME", "https")
    
    # Vercel specific settings
    if os.getenv("VERCEL"):
        # Use in-memory SQLite for Vercel (stateless)
        SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
