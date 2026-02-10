# shared_database_manager.py
import os
import logging
from pathlib import Path
from typing import Optional
import threading
from .database import SharedDatabase

class SharedDatabaseManager:
    """Singleton manager for shared database access across multiple applications"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the shared database manager"""
        # Get database path from environment or use default
        print(f"Path home: {Path(__file__).parent}")
        self.db_path = os.getenv(
            os.path.join(Path(__file__).parent, "SHARED_DATABASE_PATH"),
            os.path.join(Path(__file__).parent, "data", "shared_database.db")
        )
        print(f"Path home code db: {self.db_path}")
        
        self.db_path_workflow = os.getenv(
            os.path.join(Path(__file__).parent, "SHARED_WORKFLOW_DB_PATH"),
            os.path.join(Path(__file__).parent, "data", "shared_workflow.db")
        )
        print(f"Path home code db: {self.db_path_workflow}")


        # Ensure directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        os.makedirs(os.path.dirname(self.db_path_workflow), exist_ok=True)
        
        # Configure shared logger
        self.logger = logging.getLogger("shared_database")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Initialize the workflow database
        self.workflow_database = SharedDatabase(
            db_path=self.db_path_workflow,
            logger_instance=self.logger
        )
        # Initialize the database
        self.database = SharedDatabase(
            db_path=self.db_path,
            logger_instance=self.logger
        )
        
        self.logger.info(f"Shared database initialized at: {self.db_path}")
    
    def get_database(self, type:str) -> SharedDatabase:
        """Get the shared database instance"""
        if type == "workflow":
            return self.workflow_database
        else:
            return self.database
    
    def get_db_path(self) -> str:
        """Get the database file path"""
        return self.db_path

    def reset_connection(self):
        """Reset the database connection (useful for long-running apps)"""
        self.logger.info("Resetting database connection...")
        self.database = SharedDatabase(
            db_path=self.db_path,
            logger_instance=self.logger
        )

# Singleton instance getter
def get_shared_database(type:str) -> SharedDatabase:
    """Get the shared database instance (preferred way)"""
    return SharedDatabaseManager().get_database(type)