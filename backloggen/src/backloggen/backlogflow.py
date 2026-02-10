
from crewai.flow.flow import Flow, start, listen, router

from crewai import Crew
from typing import Dict
import re

import json
from backloggen.models.userstories import ProductBacklog, BacklogFlowState, BacklogReview
from backloggen.create_backlog_crew.crew import CreateBacklogCrew
from backloggen.utils.logger import get_logger
from backloggen.tools.data_services_tool import (
    SaveBacklogTool, 
    SaveRequirementDocTool, 
    SaveReviewFeedbackTool, 
    UpdateBacklogTool,
)
from time import sleep

logger = get_logger(__name__)   

def clean_output(text: str) -> str:
    """Remove markdown code fences from output"""
    # Remove ```markdown, ```json, or ``` markers
    text = re.sub(r'^```(?:markdown|json)?\s*\n', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n```\s*$', '', text, flags=re.MULTILINE)
    cleaned = text.strip()
    return cleaned

class ProductBacklogFlow(Flow[BacklogFlowState]):
    """Main flow for iterative backlog generation and review"""
    
    def __init__(self, max_iterations: int = 20):
        super().__init__()
        self.state.iteration = 0
        self.state.max_iterations = max_iterations
        logger.info("inside init of Product Backlog Flow")
        # Convert state to dictionary for crew inputs

    @start()
    def initialize_flow(self):
        """Initialize the flow with project details"""
        try:

            logger.info("Initializing Product Backlog Flow")
            logger.info(f"Max iterations: {self.state.max_iterations}")
    
            self.crew_instance = CreateBacklogCrew()
            # Store agents and tasks as instance variables, NOT in state (to avoid serialization issues)
            self.agents = [self.crew_instance.requirement_analyst(), 
                        self.crew_instance.backlog_creator_agent(),
                        self.crew_instance.backlog_review_agent(),
                        self.crew_instance.backlog_update_agent()
                        ]
            self.tasks = [self.crew_instance.requirement_analysis_task(), 
                        self.crew_instance.backlog_creation_task(),
                        self.crew_instance.whole_backlog_review_task(),
                        self.crew_instance.whole_backlog_update_task()
                        ] 

        except Exception as e:
            logger.error(f"Failed to initialize flow: {str(e)}", exc_info=True)
            return "handling_errors"

        return "Initialization_complete"

    @listen("initialize_flow")
    def generate_requirement_document(self):
        """Generate requirement document"""
        logger.info("Generating requirement document")
        try:
            crew = Crew(agents=[self.agents[0]], tasks=[self.tasks[0]], process="sequential", verbose=True)
            result = crew.kickoff(inputs=self.state.model_dump())
            # Clean markdown code fences from output
            self.state.requirement_doc = clean_output(result.raw)

            tool_result = SaveRequirementDocTool().run(self.state.project_id, self.state.requirement_doc)
            self.state.requirement_doc_id = tool_result.get('document_id') if isinstance(tool_result, dict) else tool_result
            logger.info(f"Requirement document saved with ID: {self.state.requirement_doc_id}")
        except Exception as e:
            logger.error(f"Failed to generate requirement document: {str(e)}")
            return "Handling_errors"

        return "requirement_generation_complete"


    @listen("generate_requirement_document")
    def generate_product_backlog(self)->router:
        """Generate product backlog"""
        logger.info("Generating product backlog")
        agent = self.agents[1]
        task = self.tasks[1]
        # task.agent = agent
        try:
            sleep(5)
            crew = Crew(agents=[agent], tasks=[task], process="sequential", verbose=True)
            result = crew.kickoff(inputs=self.state.model_dump())

            # Clean markdown code fences and parse JSON
            cleaned_output = clean_output(result.raw)
            cleaned_dict = json.loads(cleaned_output)
            logger.info(f"Product backlog generated (cleaned): {cleaned_dict}")
            self.state.current_backlog = ProductBacklog(**cleaned_dict)

            # Convert ProductBacklog object to JSON string for database storage
            if isinstance(self.state.current_backlog, ProductBacklog):
                logger.info(f"state current backlog isinstance of ProductBacklog")
                backlog_json = self.state.current_backlog.model_dump_json(indent=4)
            else:
                logger.info(f"state current backlog isinstance else -- ProductBacklog")
                backlog_json = str(self.state.current_backlog)
            
            tool_result = SaveBacklogTool().run(
                self.state.project_id, 
                self.state.requirement_doc_id, 
                backlog_json,
                status="draft"
            )
            self.state.backlog_id = tool_result.get('backlog_id') if isinstance(tool_result, dict) else tool_result
            logger.info(f"Backlog saved with ID: {self.state.backlog_id}")
        except Exception as e:
            logger.error(f"Failed to generate backlog: {str(e)}")
            return "Handling_errors"
        
        return "backlog_generated"


    @listen("generate_product_backlog")
    def generate_backlog_review(self):
        """Generate backlog review"""
        logger.info("Generating backlog review")
        try:
            sleep(5)
            agent = self.agents[2]
            task = self.tasks[2]

            self.state.iteration += 1
            crew = Crew(agents=[agent], tasks=[task], process="sequential", verbose=True)
            result = crew.kickoff(inputs=self.state.model_dump())

            cleaned_output = clean_output(result.raw)
            cleaned_dict = json.loads(cleaned_output)
            logger.info(f"Backlog review generated (cleaned): {cleaned_dict}")
            self.state.backlog_review = BacklogReview(**cleaned_dict)

            # Convert backlog review to JSON string for database storage
            if isinstance(self.state.backlog_review, BacklogReview):
                backlog_review_json = self.state.backlog_review.model_dump_json(indent=4)
                logger.info(f"Backlog review parsed if instance: {backlog_review_json}")
            else:
                backlog_review_json = str(self.state.backlog_review) 
                logger.info(f"Backlog review parsed else if instance: {backlog_review_json}")

            logger.info(f"saving backlog review")
            tool_result = SaveReviewFeedbackTool().run(
                self.state.project_id, 
                self.state.backlog_id, 
                self.state.iteration, 
                None,
                None,
                None,
                backlog_review_json
            )
            logger.info(f"Backlog review saved: {tool_result}")


        except Exception as e:
            logger.error(f"Failed to generate backlog review: {str(e)}")
            return "Handling_errors"
        return "backlog_review_completed"

    @listen("generate_backlog_review")
    def update_backlog(self)-> router:
        """Update backlog"""
        logger.info("Updating backlog---------------------------------------------------------------")
        try:
            sleep(5)
            agent = self.agents[3]
            task = self.tasks[3]

            crew = Crew(agents=[agent], tasks=[task], process="sequential", verbose=True)
            result = crew.kickoff(inputs=self.state.model_dump())

            cleaned_output = clean_output(result.raw)
            cleaned_dict = json.loads(cleaned_output)
            logger.info(f"Updated Backlog (from json_dict) saved: {cleaned_dict}")
            self.state.current_backlog = ProductBacklog(**cleaned_dict)

            # Convert backlog review to JSON string for database storage
            if isinstance(self.state.current_backlog, ProductBacklog):
                backlog_json = self.state.current_backlog.model_dump_json(indent=4)
                logger.info(f"Backlog updated if instance: {backlog_json}")
            else:
                backlog_json = str(self.state.current_backlog) 
                logger.info(f"Backlog updated else else if instance: {backlog_json}")

            logger.info(f"Saving the backlog")
            tool_result = UpdateBacklogTool().run(
                self.state.backlog_id, 
                backlog_json
            )
            logger.info(f"Backlog saved: {tool_result}")
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse backlog JSON: {str(e)}")
            return "Handling_errors"
        except Exception as e:
            logger.error(f"Failed to update backlog: {str(e)}")
            return "Handling_errors"
        return "decide_next_step"

 
    @router("update_backlog")
    def evaluate_next_step(self, result):
        """Decide next step"""
        logger.info(f"Deciding next step {result}")
        if result == "Handling_errors":
            return "Handling_errors"
        logger.info(f"Iteration: {self.state.iteration}")
        if self.state.backlog_review is None and self.state.iteration > 0:
            logger.info("Backlog review is None so return to finalize_flow")
            return "finalize_flow"

        if self.state.iteration < self.state.max_iterations:
            logger.info("Not max iterations so return to generate_backlog_review")
            return "generate_product_backlog"
        else:
            logger.info("Max iterations so return to finalize_flow")
            return "finalize_flow"


    @listen("finalize_flow")
    def end_flow(self):
        """Finalize flow"""
        logger.info("Ending the flow. process completed")
        return None

    @listen("Handling_errors")
    def handle_errors(self)-> None:
        """Handle errors"""
        logger.info("Handling errors method entered. Exiting the process")
        exit(0)