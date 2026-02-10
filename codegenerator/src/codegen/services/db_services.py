

# Add workspace root to path to allow importing shared_db
import sys
from pathlib import Path
from codegen.utils.logger import get_logger
root_path = Path(__file__).resolve().parents[4]
print(f"Root path: {root_path}")
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from shared_db import get_shared_database, SharedDatabase

logger = get_logger(__name__)

class DBServices():
    def __init__(self, db_type:str = "code"):
        self.db = get_shared_database(db_type)
        logger.info("DB connection established")

    def get_database(self):
        logger.info("Getting database from shared_db")
        return self.db

    def get_latest_backlog_id(self):
        logger.info("Getting latest backlog id from database")
        return self.db.get_latest_backlog_id()

    def get_backlog(self, backlog_id:int):
        logger.info("Getting backlog from database")
        return self.db.get_backlog_item(backlog_id)

    def saveHLD(self, project_id:int, backlog_id:int, hld_content:str):
        logger.info("Saving HLD to database")
        return self.db.save_hld_document(project_id,backlog_id, hld_content, "Application Architect")

    def updateHLD(self, hld_id:int, hld_content:str, hld_reviews:str):
        logger.info("Updating HLD to database")
        return self.db.update_hld_document(hld_id, hld_content, hld_reviews)

    def get_hld(self, hld_id:int):
        logger.info("Getting HLD from database")
        return self.db.get_hld_document(hld_id)

    def saveLLD(self, project_id:int, backlog_id:int, hld_id:int, epic_id:int, lld_content:str):
        logger.info("Saving LLD to database")
        return self.db.save_lld_document(project_id,backlog_id, hld_id, epic_id, lld_content, "Application Architect")

    def updateLLD(self, item_id:int, hld_id:int, epic_id:int, lld_content:str, feedback:str):
        logger.info("Updating LLD to database")
        return self.db.update_lld_document(item_id, hld_id, epic_id, lld_content, feedback)

    def get_lld(self, item_id:int, hld_id:int, epic_id:int):
        logger.info("Getting LLD from database")
        return self.db.get_lld_document(item_id, hld_id, epic_id)