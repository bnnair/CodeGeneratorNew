import sqlite3
from pathlib import Path
import os, json
from utils.logger import get_logger

logger = get_logger(__name__)

parent_dir = Path(__file__).parent
db_path = os.path.join(parent_dir,"database","design_review_workflow.db")
print(f"db path ---->{db_path}")


conn = sqlite3.connect(db_path, check_same_thread=False)
print(f"conn ---->{conn}")
# Enable WAL mode for better performance
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA busy_timeout = 5000")
conn.execute("PRAGMA foreign_keys = ON")


# cursor = conn.cursor()

# cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
# tables = cursor.fetchall()
# print(f"Tables in database: {[t[0] for t in tables]}")

# for table in tables:
#     print(f"Table: {table[0]}")
#     cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
#     count = cursor.fetchone()[0]
#     print(f"{table[0]}: {count} records")
    
#     # # Show sample records
#     if count > 0:
#         cursor.execute(f"SELECT * FROM {table[0]} LIMIT 1")
#         samples = cursor.fetchall()
#         print(f"Sample: {samples}")


"""Verify data was actually saved to database."""
cursor = conn.cursor()
thread_id = "code_generator_design_workflow"
logger.info(f"thread_id ---->{thread_id}")
try:
    # Check checkpoints table
    cursor.execute(
        "SELECT COUNT(*) FROM checkpoints WHERE thread_id = ?", 
        (thread_id,)
    )
    checkpoint_count = cursor.fetchone()[0]
    logger.info(f"checkpoint_count ---->{checkpoint_count}")
    # Check writes table  
    cursor.execute(
        "SELECT COUNT(*) FROM writes WHERE checkpoint_id IN (SELECT checkpoint_id FROM checkpoints WHERE thread_id = ?)",
        (thread_id,)
    )
    write_count = cursor.fetchone()[0]
    logger.info(f"write_count ---->{write_count}")
    # Show actual data saved
    cursor.execute(
        "SELECT checkpoint_id, parent_checkpoint_id, metadata FROM checkpoints WHERE thread_id = ? ORDER BY checkpoint_id",
        (thread_id,)
    )
    checkpoints = cursor.fetchall()
    
    logger.info("=" * 60)
    logger.info("DATABASE SAVE VERIFICATION")
    logger.info("=" * 60)
    logger.info(f"Thread ID: {thread_id}")
    logger.info(f"Checkpoints saved: {checkpoint_count}")
    logger.info(f"State writes saved: {write_count}")
    
    if checkpoint_count > 0:
        logger.info("SUCCESS: Data IS being saved to database!")
        for cp in checkpoints:
            # logger.info(f"cp->{cp[2]}")
            # logger.info(f"  Checkpoint {cp[0]} (parent: {cp[1]})")
            metadata = json.loads(cp[2])
            logger.info(f"    Metadata: {metadata.get('step', 'N/A')}")
    else:
        logger.error("ERROR: No checkpoints saved!")
        logger.error("Possible reasons:")
        logger.error("1. Graph compilation failed")
        logger.error("2. Thread_id not being used in invoke()")
        logger.error("3. Workflow ending immediately")
        
except Exception as e:
    logger.error(f"Error verifying save: {e}")