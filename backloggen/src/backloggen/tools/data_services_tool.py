"""
Data service tools for CrewAI agents to interact with the RequirementsDatabase.
Each tool wraps specific database operations with proper Pydantic schemas.
"""
import os
import json
import sys
from typing import Type, Optional, Dict, Any, Union
from crewai.tools import BaseTool
from pathlib import Path
from pydantic import BaseModel, Field, PrivateAttr
from backloggen.utils.logger import get_logger
from backloggen.models.userstories import (
    SaveBacklogInput,
    UpdateBacklogInput,
    GetBacklogInput,
    SaveReviewInput,
    SaveRequirementDocInput,
    CreateProjectInput,
    Review,
    BacklogReview
)
# Add the shared_database module to the path
from dotenv import load_dotenv
load_dotenv()

# Add workspace root to path to allow importing shared_db
import sys
root_path = Path(__file__).resolve().parents[4]
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from shared_db import get_shared_database, SharedDatabase

logger = get_logger(__name__)

# ============================================================================
# CrewAI Tools
# ============================================================================

class SaveBacklogTool(BaseTool):
    """Tool for saving backlog items to the database"""
    name: str = "save_backlog_tool"
    description: str = (
        """Saves a product backlog to the database. Use this function after creating a product backlog
        to persist the backlog in the database.
        Requires project_id, requirement_doc_id, and the backlog content as a JSON string."""
    )
    args_schema: Type[BaseModel] = SaveBacklogInput
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, project_id: int, requirement_doc_id: int, backlog_content: str, status: str,
             created_by: str = "backlog_creator_agent") -> Dict[str, Any]:
        """Save backlog to database"""
        try:
            backlog_id = self._db.add_backlog_item(
                project_id=project_id,
                requirement_doc_id=requirement_doc_id,
                backlog=backlog_content,
                status = status,
                created_by=created_by
            )
            logger.info(f"Backlog saved successfully with ID: {backlog_id}")
            return {
                "success": True,
                "backlog_id": backlog_id,
                "message": f"Backlog saved with ID {backlog_id}"
            }
        except Exception as e:
            logger.error(f"Failed to save backlog: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to save backlog"
            }


class UpdateBacklogTool(BaseTool):
    """Tool for updating existing backlog items"""
    name: str = "update_backlog tool"
    description: str = (
        "Updates the existing product backlog into the database. Use this after refining or modifying the product backlog. "
        "Requires the backlog_id and the updated backlog content as a JSON string."
    )
    args_schema: Type[BaseModel] = UpdateBacklogInput
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, backlog_id: int, backlog_content: str) -> Dict[str, Any]:
        """Update backlog in database"""
        logger.info(f"Updating backlog {backlog_id}")
        try:
            # backlog_json = json.dumps(backlog_content)
            self._db.update_backlog_item(
                item_id=backlog_id,
                backlog_items=backlog_content
            )
            logger.info(f"Backlog {backlog_id} updated successfully")
            return {
                "success": True,
                "backlog_id": backlog_id,
                "message": f"Backlog {backlog_id} updated successfully"
            }
        except Exception as e:
            logger.error(f"Failed to update backlog: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update backlog"
            }


class GetBacklogTool(BaseTool):
    """Tool for retrieving backlog items from the database"""
    name: str = "get_backlog"
    description: str = (
        "Retrieves a backlog item from the database by its ID. "
        "Returns the complete backlog data including content, timestamps, and metadata."
    )
    args_schema: Type[BaseModel] = GetBacklogInput
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, backlog_id: int) -> Dict[str, Any]:
        """Get backlog from database"""
        try:
            logger.info(f"Retrieving backlog with backlog id : {backlog_id}")
            backlog = self._db.get_backlog_item(backlog_id)
            # logger.info(f"backlog -----{backlog['backlog_content']}")
            backlog_dict = backlog["backlog_content"]
            # logger.info(f"backlog_dict -----{backlog_dict}")
            if backlog:
                logger.info(f"Retrieved backlog {backlog_id}")
                return {
                    "success": True,
                    "backlog": backlog_dict,
                    "message": "Backlog retrieved successfully"
                }
            else:
                logger.warning(f"Backlog {backlog_id} not found")
                return {
                    "success": False,
                    "message": f"Backlog {backlog_id} not found"
                }
        except Exception as e:
            logger.error(f"Failed to retrieve backlog: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve backlog"
            }


class GetBacklogIdTool(BaseTool):
    """Tool for getting the backlog ID by project ID"""
    name: str = "get_backlog_id"
    description: str = (
        "Retrieves the ID of the most recently created backlog item. "
        "Useful for getting the current backlog to review or update."
    )
    args_schema: Type[BaseModel] = GetBacklogInput  # No input required
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, project_id: int) -> Dict[str, Any]:
        """Get latest backlog ID"""
        try:
            backlog_id = self._db.get_backlog_id(project_id)
            if backlog_id:
                logger.info(f"Latest backlog ID: {backlog_id}")
                return {
                    "success": True,
                    "backlog_id": backlog_id,
                    "message": f"Latest backlog ID is {backlog_id}"
                }
            else:
                logger.warning("No backlog items found")
                return {
                    "success": False,
                    "message": "No backlog items found in database"
                }
        except Exception as e:
            logger.error(f"Failed to get latest backlog ID: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to get latest backlog ID"
            }



class GetLatestBacklogIdTool(BaseTool):
    """Tool for getting the latest backlog ID"""
    name: str = "get_latest_backlog_id"
    description: str = (
        "Retrieves the ID of the most recently created backlog item. "
        "Useful for getting the current backlog to review or update."
    )
    args_schema: Type[BaseModel] = GetBacklogInput  # No input required
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self) -> Dict[str, Any]:
        """Get latest backlog ID"""
        try:
            rowids = self._db.get_latest_backlog_id()
            if rowids:
                backlog_id = rowids[0]
                project_id = rowids[1]
                logger.info(f"Latest backlog ID: {backlog_id}")
                logger.info(f"Latest project ID: {project_id}")
                return {
                    "success": True,
                    "backlog_id": backlog_id,
                    "project_id": project_id,
                    "message": f"Latest backlog ID is {backlog_id} and project id is {project_id}"
                }
            else:
                logger.warning("No backlog items found")
                return {
                    "success": False,
                    "message": "No backlog items found in database"
                }
        except Exception as e:
            logger.error(f"Failed to get latest backlog ID: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to get latest backlog ID"
            }


class SaveReviewFeedbackTool(BaseTool):
    """Tool for saving review feedback"""
    name: str = "save_review_feedback"
    description: str = (
        """ Saves the review feedback for a product backlog to the database. Use this function after 
        reviewing the product backlog to save the feedback to the database.
        Requires project_id, backlog_id, iteration_id, reviews (as dict or JSON string), and status."""
    )
    args_schema: Type[BaseModel] = SaveReviewInput
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, project_id: int, backlog_id: int, 
              iteration_id: int, epic_id:int, epic_contents: str, epic_reviews: str, backlog_reviews: str, status: str = "open",  
              created_by: str = "review_agent") -> Dict[str, Any]:
        """Save review feedback to database"""
        
        if isinstance(epic_reviews, dict):
            epic_reviews = json.dumps(epic_reviews)

        if isinstance(backlog_reviews, dict):
            backlog_reviews = json.dumps(backlog_reviews)
            
        try:
            review_id = self._db.add_review_feedback(
                project_id=project_id,
                backlog_id=backlog_id,
                iteration_id=iteration_id,
                epic_id=epic_id,
                epic_contents=epic_contents,
                epic_reviews=epic_reviews,
                backlog_reviews=backlog_reviews,
                status=status,
                created_by=created_by
            )
            logger.info(f"Review saved with ID: {review_id}")
            return {
                "success": True,
                "review_id": review_id,
                "message": f"Review saved with ID {review_id}"
            }
        except Exception as e:
            logger.error(f"Failed to save feedback: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to save feedback"
            }


class SaveRequirementDocTool(BaseTool):
    """Tool for saving requirement documents"""
    name: str = "save_requirement_document"
    description: str = (
        "**Crucial for this task:** Saves the final requirement specification document to the project database. "
        "**Always use this** after saving the document to database to permanently store your work and obtain its unique document_id. "
        "Without this, your analysis will not be recorded."
    )
    args_schema: Type[BaseModel] = SaveRequirementDocInput
    _db: SharedDatabase = PrivateAttr()
    logger.info("Initializing SaveRequirementDocTool")
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._db = get_shared_database()
    
    def _run(self, project_id: int, content: str, 
             created_by: str = "requirement_analyst_agent") -> Dict[str, Any]:
        """Save requirement document to database and file"""
        try:
            # Save to database
            doc_id = self._db.save_requirement_document(
                project_id=project_id,
                content=content,
                created_by=created_by
            )
            logger.info(f"Requirement document saved with ID: {doc_id}")
            
            return {
                "success": True,
                "document_id": doc_id,
                "message": f"Requirement document saved with ID {doc_id}"
            }
        except Exception as e:
            logger.error(f"Failed to save requirement document: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to save requirement document"
            }


class CreateProjectTool(BaseTool):
    """Tool for creating a new project"""
    name: str = "create_project"
    description: str = (
        "Creates a new project in the database. "
        "Use this at the start of the workflow. Returns the new project_id."
    )
    args_schema: Type[BaseModel] = CreateProjectInput
    _db: SharedDatabase = PrivateAttr()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        logger.info("Creating a new project")
        self._db = get_shared_database()
    
    def _run(self, name: str, description: str, user_requirements: str, 
             tech_stack: Union[str, dict] = "") -> Dict[str, Any]:
        """Create a new project"""
        try:
            # Handle tech_stack being a dict
            if isinstance(tech_stack, dict):
                tech_stack = json.dumps(tech_stack)
                
            logger.info(f"Project: {name} - {description}")
            project_id = self._db.create_project(
                name=name,
                description=description,
                user_requirements=user_requirements,
                tech_stack=tech_stack
            )
            logger.info(f"Project created with ID: {project_id}")
            return {
                "success": True,
                "project_id": project_id,
                "message": f"Project created with ID {project_id}"
            }
        except Exception as e:
            logger.error(f"Failed to create project: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create project"
            }
