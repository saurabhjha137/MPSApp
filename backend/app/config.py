import os
from dotenv import load_dotenv
from sqlalchemy.pool import NullPool, StaticPool

load_dotenv()

_SECRET_KEY = os.getenv("SECRET_KEY", "dev-mps-secret-change-in-production")


def _engine_options(url: str) -> dict:
    if url.startswith("sqlite:///:memory:"):
        return {"poolclass": StaticPool, "connect_args": {"check_same_thread": False}}
    if url.startswith("sqlite"):
        return {"poolclass": NullPool}
    return {
        "pool_size": 3,
        "max_overflow": 2,
        "pool_recycle": 280,
        "pool_pre_ping": True,
    }


_db_url = os.getenv("DATABASE_URL", "sqlite:///mps_local.db")


class Config:
    SECRET_KEY = _SECRET_KEY
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = _engine_options(_db_url)
    JSON_SORT_KEYS = False
    CUSTOMER_FRONTEND_URL = os.getenv("CUSTOMER_FRONTEND_URL", "http://localhost:7001")
    ADMIN_FRONTEND_URL = os.getenv("ADMIN_FRONTEND_URL", "http://localhost:7002")
    CORS_ORIGINS = [
        CUSTOMER_FRONTEND_URL,
        ADMIN_FRONTEND_URL,
        "http://127.0.0.1:7001",
        "http://127.0.0.1:7002",
    ]


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = _engine_options("sqlite:///:memory:")
