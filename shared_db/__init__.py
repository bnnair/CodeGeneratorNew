"""
Shared Database Module for multi-application access
"""
from .database import SharedDatabase
from .shared_database_manager import get_shared_database, SharedDatabaseManager

__version__ = "1.0.0"
__all__ = [
    "SharedDatabase",
    "get_shared_database",
    "SharedDatabaseManager"
]