#!/usr/bin/env python
import sys
import warnings
import json
from backloggen.utils.logger import get_logger
from datetime import datetime
import signal

# Windows patch for signal.SIGHUP
if not hasattr(signal, 'SIGHUP'):
    signal.SIGHUP = 1  # Dummy value for Windows

from backloggen.create_backlog_crew.crew import CreateBacklogCrew
from backloggen.tools.data_services_tool import CreateProjectTool
from backloggen.models.userstories import ProductBacklog, BacklogReview, BacklogFlowState
from backloggen.backlogflow import ProductBacklogFlow
from backloggen.updatebacklogflow import UpdateBacklogFlow
from backloggen.updatefullbacklogflow import UpdateFullBacklogFlow


warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

logger = get_logger(__name__)



def get_input():
        ## USer input
        user_input = {
            'project_name': 'Automated Web Trading Platform',
            'description': '''A web-based trading application that automatically executes predefined trading strategies 
                using Zerodha API with real-time market data analysis and automated order execution.''',
            'user_requirements': """
            The system should provide:
            1. Secure Zerodha API integration with encrypted credential storage and OAuth2 authentication
            2. Real-time market data streaming for stocks, indices, and derivatives
            3. Strategy configuration interface for creating, testing, and deploying trading algorithms
            4. Automated order execution based on predefined strategy triggers and conditions
            5. Portfolio dashboard with live P&L, position tracking, and performance analytics
            6. Backtesting module to validate strategies against historical data
            7. Risk management features including position sizing, stop-loss, and exposure limits
            8. Trade journal with automated logging of all executions and strategy decisions
            9. Real-time alerts and notifications for strategy triggers and system events
            10. No Audit trail logging, localization, multi-language support, third-party integrations, infrastructure concerns, 
                accessibility features, and any other non-functional requirements.
            11. Comprehensive user documentation and help resources
            12. no mobile app or mobile-specific features
            13. no cloud environment. Everything on premise.
            14. use local data storage and processing only.
            15. only one user role - individual trader
            16. no batch jobs or offline capabilities
            17. system should handle API rate limits and errors gracefully
            18. system should be modular to allow future enhancements and strategy additions
            19. system should comply with all relevant financial regulations and data privacy laws
            20. Simple UI not much complex
            """,
            'tech_stack': {
                'frontend': 'React with TypeScript, Chart.js/D3.js, WebSocket client',
                'backend': 'Python (FastAPI), Celery for async tasks, Redis for caching',
                'database': 'sqllite for user data, TimescaleDB for market data',
                'broker_integration': 'Zerodha Kite API, pykiteconnect SDK',
                'real_time_processing': 'WebSocket, Redis Pub/Sub, Kafka for event streaming',
                'infrastructure': 'Docker, Nginx'
            }
        }




        inputs = {
            'project_name': user_input['project_name'],
            'description': user_input['description'],
            'user_requirements': user_input['user_requirements'],
            'tech_stack': json.dumps(user_input['tech_stack']),  # Convert dict to JSON string
            'current_year': str(datetime.now().year)
        }

        logger.info(f"project_name : {inputs['project_name']}")
        logger.info(f"description : {inputs['description']}")
        logger.info(f"user_requirements : {inputs['user_requirements']}")
        logger.info(f"tech_stack : {inputs['tech_stack']}")
        logger.info(f"current_year : {inputs['current_year']}")

        return inputs


def run():
    """
    Run the crew.
    """
    try:

        # inputs = get_input()
        # create_project_tool = CreateProjectTool()
        # response = create_project_tool.run(inputs['project_name'], inputs['description'], inputs['user_requirements'], inputs['tech_stack'])
        # logger.info(f"Project created with ID: {response['project_id']}")
        # inputs.update({"project_id": response['project_id']})
        # logger.info(f"Project ID: {inputs['project_id']}")
        
        # backlog_flow = ProductBacklogFlow()
        # backlog_flow.state.project_id = inputs['project_id']
        # backlog_flow.state.project_name = inputs['project_name']
        # backlog_flow.state.user_requirements = inputs['user_requirements']
        # backlog_flow.state.tech_stack = inputs['tech_stack']
        
        # # backlog_flow.plot()
        # result = backlog_flow.kickoff()
        # logger.info(f"Backlog flow kickoff result: {result}")


# ##############   Update the full backlog flow    #####################
        # logger.info(f"..................................Update Backlog flow instantiated..................")
        # update_full_backlog_flow= UpdateFullBacklogFlow()
        # result = update_full_backlog_flow.kickoff()
        # logger.info(f"Update full backlog flow kickoff result: {result}")
##############   Update the backlog flow    #####################
        update_backlog_flow= UpdateBacklogFlow()
        # update_backlog_flow.state.project_id = inputs['project_id']
        # update_backlog_flow.state.backlog_id = backlog_flow.state.backlog_id
        # update_backlog_flow.state.project_name = inputs['project_name']
        # update_backlog_flow.state.user_requirements = inputs['user_requirements']
        # update_backlog_flow.state.tech_stack = inputs['tech_stack']

        # update_backlog_flow.plot()
        result = update_backlog_flow.kickoff()
        logger.info(f"Update backlog flow kickoff result: {result}")

        
    except Exception as e:
        logger.error(f"An error occurred while running the crew: {e}")
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = get_input()
    filename = "backloggen.pkl"
    n_iterations =2
    try:
        create_project_tool = CreateProjectTool()
        response = create_project_tool.run(inputs['project_name'], inputs['description'], inputs['user_requirements'], inputs['tech_stack'])
        logger.info(f"Project created with ID: {response['project_id']}")
        inputs.update({"project_id": response['project_id']})
        logger.info(f"Project ID: {inputs['project_id']}")


        Backloggen().crew().train(n_iterations=n_iterations, filename=filename, inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        Backloggen().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "project_name": "AI LLMs",
        "current_year": str(datetime.now().year)
    }

    try:
        Backloggen().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "project_name": "",
        "current_year": ""
    }

    try:
        result = Backloggen().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
