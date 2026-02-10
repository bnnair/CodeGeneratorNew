from crewai import Agent, Crew, Process, Task
from crewai.tools import tool
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.flow.flow import Flow, listen, start

from typing import List, Dict, Any
from pathlib import Path
from backloggen.utils.monitor import agent_thought_monitor
from backloggen.services.crewai_llm_adapter import FactoryLLMAdapter
from backloggen.models.userstories import ProductBacklog, BacklogReview, Review, BacklogFlowState, Epics
from backloggen.utils.logger import get_logger
from backloggen.tools.data_services_tool import (   
    CreateProjectTool,
    SaveBacklogTool,
    SaveRequirementDocTool
)

logger = get_logger(__name__)
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators


@CrewBase
class CreateBacklogCrew():
    """CreateBacklogCrew crew"""

    def __init__(self):
        self.agents: List[BaseAgent]
        self.tasks: List[Task]

        self.llm_model = FactoryLLMAdapter(
            model_type="mistral",
            provider_name="openrouter", 
            temperature=0.7
        )

        self.parent_path = Path(__file__).parent.parent
        self.output_dir = self.parent_path / "output"
        self.output_dir.mkdir(exist_ok=True) 

        # # Instantiate the tools
        # self.save_doc_tool = SaveRequirementDocTool()
        # self.save_backlog_tool = SaveBacklogTool()

        logger.info("Backloggen crew initialized with agents, task and llm model")
    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools

    # def req_analyst_guardrail_function(self,task_output: str):
    #     # Check if tool was called in agent's execution
    #     logger.info(f"REquirement Analyst Guardrail function called")
    #     logger.info(f"Task output description: {task_output.description}")
    #     logger.info(f"Task output Raw : {task_output.raw}")  



    # def backlog_create_guardrail_function(self,task_output: str):
    #     # Check if tool was called in agent's execution
    #     logger.info(f"Backlog Create Guardrail function called")
    #     logger.info(f"Task output description: {task_output.description}")  
    #     logger.info(f"Task output Raw : {task_output.raw}")   



    @agent
    def requirement_analyst(self) -> Agent:
        logger.info("Requirement analyst agent initialized")
        return Agent(
            config=self.agents_config['requirement_analyst'],
            llm=self.llm_model,
            # step_callback=agent_thought_monitor,
            verbose=True
        )

    @agent
    def backlog_creator_agent(self) -> Agent:
        logger.info("Backlog creator agent initialized")
        return Agent(
            config=self.agents_config['backlog_creator_agent'], # type: ignore[index]
            llm=self.llm_model,
            # step_callback=agent_thought_monitor,
            verbose=True
        )


    @agent
    def backlog_review_agent(self) -> Agent:
        logger.info("Backlog review agent initialized")
        return Agent(
            config=self.agents_config['backlog_review_agent'], # type: ignore[index]
            llm=self.llm_model,
            verbose=True
        )   

    @agent
    def backlog_update_agent(self) -> Agent:
        logger.info("Backlog updater agent initialized")
        return Agent(
            config=self.agents_config['backlog_update_agent'], # type: ignore[index]
            llm=self.llm_model,
            # step_callback=agent_thought_monitor,
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def requirement_analysis_task(self) -> Task:
        logger.info("Requirement analyst task initialized")
        return Task(
            config=self.tasks_config['requirement_analysis_task'], # type: ignore[index]
            output_file= str(self.output_dir / 'requirement_doc.md'),
            # tools=[SaveRequirementDocTool()],  # Assign tool at task level to ensure usage
            # callback=self.req_analyst_guardrail_function,
            verbose=True,
        )

    @task
    def backlog_creation_task(self) -> Task:
        logger.info("Backlog creator task initialized")
        return Task(
            config=self.tasks_config['backlog_creation_task'], # type: ignore[index]
            output_json=ProductBacklog,
            output_file= str(self.output_dir / 'backlog.json'),
            verbose=True,
        )

    @task
    def whole_backlog_review_task(self) -> Task:
        logger.info("whole Backlog review task initialized")
        return Task(
            config=self.tasks_config['whole_backlog_review_task'], # type: ignore[index]
            output_json=BacklogReview,
            output_file= str(self.output_dir / 'whole_backlog_review.json'),
            verbose=True,
        )

    @task
    def whole_backlog_update_task(self) -> Task:
        logger.info("wholeBacklog updater task initialized")
        return Task(
            config=self.tasks_config['whole_backlog_update_task'], # type: ignore[index]
            output_json=ProductBacklog,
            output_file= str(self.output_dir / 'whole_backlog_update.json'),
            verbose=True,
        )

    # @crew
    # def crew(self) -> Crew:
    #     """Creates the Backloggen crew"""
    #     # To learn how to add knowledge sources to your crew, check out the documentation:
    #     # https://docs.crewai.com/concepts/knowledge#what-is-knowledge
    #     logger.info("Crew created")
    #     return Crew(
    #         agents= self.agents, # Automatically created by the @agent decorator
    #         tasks= self.tasks, # Automatically created by the @task decorator
    #         process=Process.sequential,
    #         tracing = True,
    #         verbose=True,
    #         # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
    #     )


    
    

        
