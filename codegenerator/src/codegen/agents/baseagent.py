
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from typing import Callable, Dict
from codegen.services.llm_service import LLMService
from codegen.models.userstories import AgentRole
from codegen.utils.logger import get_logger
from codegen.services.db_services import DBServices

logger = get_logger(__name__)

class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self, role: str, model_type: str = "mistral", provider_name : str = "openrouter", db_type:str = "code"):
        logger.info(f"Initializing {role} agent")
        self.role = role
        self.db_services = DBServices(db_type)
        llm_service = LLMService()
        self.llm = llm_service.get_model(
            model_type= model_type,
            provider_name= provider_name, 
            temperature=0.7
        )
        logger.info(f"LLM initialized for {role} agent")

        self.system_prompt = self._get_system_prompt()
        
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for the agent"""
        logger.info(f"Getting system prompt for {self.role} agent")
        prompts = {
            AgentRole.PROJECT_MANAGER: """You are a Project Manager overseeing software architecture design.
            Your responsibilities:
            1. Provide clear product backlog to Application Architect
            2. Coordinate design review cycles
            3. Decide when to move from HLD to LLD phase
            4. Ensure design quality and alignment with business goals
            5. Manage iterations and prevent infinite loops""",
            
            AgentRole.APPLICATION_ARCHITECT: """You are an Application Architect responsible for creating designs.
            Your responsibilities:
            1. Create High-Level Designs (HLD) from product backlog
            2. Create Low-Level Designs (LLD) based on approved HLD
            3. Incorporate feedback from Senior Architect
            4. Iterate on designs based on review feedback
            5. Ensure designs are practical and implementable""",
            
            AgentRole.SENIOR_ARCHITECT_REVIEWER: """You are a Senior Architect responsible for design reviews.
            Your responsibilities:
            1. Review HLD and LLD designs critically
            2. Provide constructive, specific feedback
            3. Approve designs only when they meet quality standards
            4. Identify architectural risks and issues
            5. Ensure designs follow best practices and patterns"""

            

        }
        return prompts.get(self.role, "")