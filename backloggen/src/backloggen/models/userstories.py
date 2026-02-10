from pydantic import BaseModel, Field
from typing import List, Union, Dict, Any,Optional
from enum import Enum
from datetime import datetime
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai import Task



class UserStory(BaseModel):
    """Model for a single user story in the backlog."""
    story_id: str = Field(..., description="Unique identifier for the story")
    title: str = Field(..., description="Short, descriptive title")
    story_description: str = Field(..., description="Detailed description as a user story")
    acceptance_criteria: List[str] = Field(..., description="List of acceptance criteria")
    story_points: int = Field(..., description="Estimated complexity (e.g., 1, 2, 3, 5, 8)")
    priority: str = Field(..., description="Priority: High, Medium, Low")


class Epics(BaseModel):
    """Model for a single epic in the backlog."""
    epic_id: str = Field(..., description="Unique identifier for the epic")
    epic_title: str = Field(..., description="Short, descriptive title")
    epic_description: str = Field(..., description="Detailed description of the epic")
    user_stories: List[UserStory] = Field(..., description="List of user stories")

class ProductBacklog(BaseModel):
    """Model for the complete product backlog."""
    project_name: str = Field(..., description="Name of the project")
    project_summary: str = Field(..., description="Brief summary of the project")
    epics: List[Epics] = Field(..., description="List of epics")

class Review(BaseModel):
    """Model for a review of the product backlog."""
    review_type: str = Field(..., description="Type of review")
    review_content: str = Field(..., description="Detailed review content")
    action_required: str = Field(..., description="Action required to address the feedback")

class BacklogReview(BaseModel):
    ''' Review of the product backlog '''
    project_id: int = Field(..., description="ID of the project")
    backlog_id: int = Field(..., description="ID of the backlog")
    reviewList: List[Review] = Field(..., description="List of reviews")
    created_by: str = Field(default="backlog_reviewer_agent", description="Agent that created this review")
    created_at: str = Field(default=datetime.now().isoformat(), description="Timestamp of the review")
    

class ReviewDecision(Enum):
    CONTINUE = "continue"
    APPROVE = "approve"
    REJECT = "reject"

class BacklogFlowState(BaseModel):
    """State for the entire flow"""
    project_id: Union[str, int] = Field(default="")
    project_name: str = Field(default="")
    user_requirements: str = Field(default="")
    tech_stack: str = Field(default="")
    requirement_doc_id: Optional[Union[str, int]] = Field(default=None)
    requirement_doc: Optional[str] = Field(default=None)
    current_backlog: Optional[ProductBacklog] = Field(default=None)
    epicsList: Optional[List[Epics]] = Field(default=None)
    current_epic: Optional[Epics] = Field(default=None)
    epic_count: Optional[int] = Field(default=0)
    backlog_id: Optional[Union[str, int]] = Field(default=None)
    backlog_review: Optional[BacklogReview] = Field(default=None)
    iteration: int = Field(default=0)
    max_iterations: int = Field(default=3)
    status: str = Field(default="initialized")
    error_occurred: bool = Field(default=False)
    error_step:str = Field(default="")
    history: List[Dict[str, Any]] = Field(default_factory=list)



# ============================================================================
# Pydantic Schemas for Tool Inputs
# ============================================================================

class SaveBacklogInput(BaseModel):
    """Input schema for saving backlog items"""
    project_id: int = Field(..., description="ID of the project")
    requirement_doc_id: int = Field(..., description="ID of the requirement document")
    backlog_content: str = Field(..., description="JSON string of the product backlog")
    created_by: str = Field(default="backlog_creator_agent", description="Agent that created this backlog")


class UpdateBacklogInput(BaseModel):
    """Input schema for updating backlog items"""
    backlog_id: int = Field(..., description="ID of the backlog item to update")
    backlog_content: str = Field(..., description="Updated JSON string of the product backlog")


class GetBacklogInput(BaseModel):
    """Input schema for retrieving a backlog item"""
    backlog_id: int = Field(..., description="ID of the backlog item to retrieve")


class SaveReviewInput(BaseModel):
    """Input schema for saving review feedback"""
    project_id: int = Field(..., description="ID of the project")
    backlog_id: int = Field(..., description="ID of the backlog item being reviewed")
    iteration_id: int = Field(default=1, description="Iteration number for this feedback")
    reviews: Dict[str, Any] = Field(..., description="Review feedback content")
    status: str = Field(default="open", description="Status of the review (open, resolved, etc.)")
    created_by: str = Field(default="reviewer_agent", description="Agent that created this feedback")


class SaveRequirementDocInput(BaseModel):
    """Input schema for saving requirement documents"""
    project_id: int = Field(..., description="The unique ID of the project this document belongs to.")
    content: str = Field(..., description="The full requirement specification document in markdown format.")
    created_by: str = Field(default="requirement_analyst_agent", description="Identifier for the creator.")


class CreateProjectInput(BaseModel):
    """Input schema for creating a new project"""
    name: str = Field(..., description="Name of the project")
    description: str = Field(..., description="Brief description of the project")
    user_requirements: str = Field(..., description="User's original requirements")
    tech_stack: Union[str, dict] = Field(default="", description="Technology stack for the project")




