"""
Database infrastructure and connection management
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool
from contextlib import contextmanager
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Connection pool
_pool: SimpleConnectionPool = None


def get_connection_pool() -> SimpleConnectionPool:
    """Get or create database connection pool"""
    global _pool

    if _pool is None:
        logger.info("Creating database connection pool...")
        _pool = SimpleConnectionPool(
            minconn=1,
            maxconn=10,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            host=settings.POSTGRES_HOST,
            port=settings.POSTGRES_PORT,
            database=settings.POSTGRES_DB
        )
        logger.info("Database connection pool created")

    return _pool


@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    pool = get_connection_pool()
    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        pool.putconn(conn)


@contextmanager
def get_db_cursor(cursor_factory=RealDictCursor):
    """Context manager for database cursors"""
    with get_db_connection() as conn:
        cursor = conn.cursor(cursor_factory=cursor_factory)
        try:
            yield cursor
        finally:
            cursor.close()


async def init_db():
    """Initialize database connection and verify setup"""
    try:
        with get_db_cursor() as cursor:
            # Verify pgvector extension
            cursor.execute("SELECT extname FROM pg_extension WHERE extname = 'vector'")
            if cursor.fetchone():
                logger.info("Database initialized successfully")
            else:
                logger.warning("pgvector extension not found")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def close_pool():
    """Close database connection pool"""
    global _pool
    if _pool:
        _pool.closeall()
        _pool = None
        logger.info("Database connection pool closed")

