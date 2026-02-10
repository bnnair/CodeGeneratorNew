
from codegen.agents.agents import ProjectManagerAgent, ApplicationArchitectAgent, SeniorArchitectAgent
from codegen.models.userstories import DevelopmentStage, DesignStage
from typing import Dict, Optional, Any, List
from datetime import datetime
from pathlib import Path
import os
from codegen.models.userstories import ProductBacklog, State, ProductBacklogPruned, HighLevelDesign, LowLevelDesign
from langgraph.graph import StateGraph, END
from codegen.utils.logger import get_logger
from codegen.utils.print import print_state
from langgraph.checkpoint.sqlite import SqliteSaver
from shared_db.shared_database_manager import get_shared_database
import sqlite3
logger = get_logger(__name__)


class CodeGeneratorWorkflow():
    """Create the design review workflow"""
    def __init__(self):
        logger.info("Creating design review workflow")
        db_path = get_shared_database("workflow").db_path
        logger.info(f"db path ---->{db_path}")

        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # creates (or connects to) a SQLite database file to store all states.
        logger.info("Creating database")
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        # Enable WAL mode for better performance
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA busy_timeout = 5000")
        self.conn.execute("PRAGMA foreign_keys = ON")

        self.memory = SqliteSaver(self.conn)
        self.execution_history: List[Dict[str, Any]] = []  # FIX: Initialize here

        self.workflow = self.create_code_generator_workflow()


    def create_code_generator_workflow(self):
        # Initialize agents
        project_manager = ProjectManagerAgent()
        senior_developer = SeniorDeveloperAgent()
        senior_reviewer = SeniorReviewerAgent()
        testing_manager = TestingManagerAgent()
        senior_tester = SeniorTesterAgent()


        workflow = StateGraph(State)
        logger.info("Graph created")
        
        # Define nodes
        workflow.add_node("project_manager", lambda state: project_manager.process(state))
        workflow.add_node("senior_developer", lambda state: senior_developer.process(state))
        workflow.add_node("senior_reviewer", lambda state: senior_reviewer.process(state))
        workflow.add_node("testing_manager", lambda state: testing_manager.process(state))
        workflow.add_node("senior_tester", lambda state: senior_tester.process(state))
        logger.info("Nodes added")
        
        # Define edges - Hierarchical flow
        workflow.set_entry_point("project_manager")
        logger.info("Entry point set")
    
        # 1. Project Manager Routing
        def route_project_manager(state: State) -> str:
            """Route from Project Manager based on stage"""
            current_stage = state.get("current_stage")
            if current_stage == DesignStage.COMPLETED or not state.get("should_continue", True):
                return END
            
            # Self-loop for phase transitions (e.g. HLD_APPROVED -> initiate LLD)
            if current_stage in [DesignStage.HLD_APPROVED, DesignStage.LLD_APPROVED]:
                return "project_manager"
                
            # Default: Assign work to Application Architect
            return "application_architect"

        workflow.add_conditional_edges(
            "project_manager",
            route_project_manager,
            {
                "application_architect": "application_architect",
                "project_manager": "project_manager",
                END: END
            }
        )

        # 2. Application Architect Routing
        def route_application_architect(state: State) -> str:
            """Route from Application Architect"""
            # If intervention needed, go to PM
            if state.get("needs_pm_intervention"):
                return "project_manager"
            
            # Default: Submit for Review
            return "senior_architect"

        workflow.add_conditional_edges(
            "application_architect",
            route_application_architect,
            {
                "project_manager": "project_manager",
                "senior_architect": "senior_architect"
            }
        )

        # 3. Senior Architect Routing
        def route_senior_architect(state: State) -> str:
            """Route from Senior Architect"""
            stage = state.get("current_stage")
            
            # Approval or Intervention -> PM
            if stage in [DesignStage.HLD_APPROVED, DesignStage.LLD_APPROVED] or state.get("needs_pm_intervention"):
                return "project_manager"
                
            # Revision -> AA
            if stage in [DesignStage.HLD_REVISION, DesignStage.LLD_REVISION]:
                return "application_architect"
                
            # Default (shouldn't happen often, but safe fallback)
            return "application_architect"

        workflow.add_conditional_edges(
            "senior_architect",
            route_senior_architect,
            {
                "project_manager": "project_manager",
                "application_architect": "application_architect"
            }
        )

        logger.info("Design review workflow compiled")
        return workflow.compile(checkpointer=self.memory)


    def start_or_resume_workflow(self, thread_id: str , initial_state : Optional[State] = None):
        """Run the complete hierarchical workflow"""
        """
        Start a new project or resume an existing one.
        If `initial_state` is provided, it starts a new thread.
        If `initial_state` is None, it resumes the existing thread.
        """
        logger.info(f"Running design review workflow with thread_id: {thread_id}")
        config = {"configurable": {"thread_id": thread_id}}

        # Clear execution history for this run
        self.execution_history = []

        logger.info("=" * 60)

        # Run the workflow
        if initial_state:
            current_state = initial_state
        else:
            current_state = self.workflow.get_state(config)
    
        # handle initial state vs resume
        if initial_state:
            logger.info(f"Starting NEW workflow with thread_id: {thread_id}")
            # Start new workflow
            result_state = self.workflow.invoke(initial_state, config=config)
            self.verify_save(thread_id)  # Check if saved
        else:
            # Resume existing workflow
            logger.info(f"Resuming EXISTING workflow with thread_id: {thread_id}")
            try:
                # Get current state from checkpoint
                current_state_obj = self.workflow.get_state(config)
                logger.info(f"Resuming from stage: {current_state_obj.values['current_stage']}")
                
                # Continue from checkpoint
                result_state = self.workflow.invoke({}, config=config)
                self.verify_save(thread_id)  # Check if saved
            except Exception as e:
                logger.error(f"Failed to resume workflow: {e}")
                logger.error("Workflow not found or error in checkpoint. Starting new instead.")
                return None
        
        # Record execution
        self.execution_history.append({
            "thread_id": thread_id,
            "final_stage": result_state.get("current_stage"),
            "timestamp": datetime.now().isoformat()
        })
        
        return result_state


    def verify_save(self, thread_id: str):
        """Verify data was actually saved to database."""
        cursor = self.conn.cursor()
        
        try:
            # Check checkpoints table
            cursor.execute(
                "SELECT COUNT(*) FROM checkpoints WHERE thread_id = ?", 
                (thread_id,)
            )
            checkpoint_count = cursor.fetchone()[0]
            
            # Check writes table  
            cursor.execute(
                "SELECT COUNT(*) FROM writes WHERE checkpoint_id IN (SELECT checkpoint_id FROM checkpoints WHERE thread_id = ?)",
                (thread_id,)
            )
            write_count = cursor.fetchone()[0]
            
            # Show actual data saved
            cursor.execute(
                "SELECT checkpoint_id, parent_checkpoint_id, metadata FROM checkpoints WHERE thread_id = ?",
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
                    logger.info(f"  Checkpoint {cp[0]} (parent: {cp[1]})")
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


    def debug_database(self):
        """Debug database contents."""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        logger.info(f"Tables in database: {[t[0] for t in tables]}")
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            logger.info(f"  {table[0]}: {count} records")
            
            # Show sample records
            if count > 0:
                cursor.execute(f"SELECT * FROM {table[0]} LIMIT 3")
                samples = cursor.fetchall()
                logger.info(f"    Sample: {samples}")


    def generate_report(self, final_state: State) -> Dict:
        """Generate a comprehensive report of the design process"""

        logger.info(f"Generating report for design process")  
        hlds = final_state.get("high_level_designs", [])
        llds = final_state.get("low_level_designs", [])
        
        report = {
            "summary": {
                "total_steps": len(self.execution_history),
                "final_stage": final_state["current_stage"],
                "hld_iterations": final_state.get("hld_iteration", 0),
                "lld_iterations": final_state.get("lld_iteration", 0),
                "hld_approved": final_state.get("hld_approved", False),
                "lld_approved": final_state.get("lld_approved", False),
                "pm_interventions": sum(1 for entry in self.execution_history 
                                    if "PM intervention" in str(entry.get("messages", "")))
            },
            "high_level_designs": [],
            "low_level_designs": [],
            "execution_timeline": self.execution_history
        }
        logger.info(f"Report generated successfully.....")
        
        # Process HLDs
        for hld_dict in hlds:
            try:
                hld = HighLevelDesign(**hld_dict)
                report["high_level_designs"].append({
                    "id": hld.id,
                    "version": hld.version,
                    "status": hld.status,
                    "created_by": hld.created_by,
                    "reviewed_by": hld.reviewed_by
                })
            except Exception as e:
                logger.error(f"Error processing HLD: {e}")
        
        # Process LLDs
        for lld_dict in llds:
            try:
                lld = LowLevelDesign(**lld_dict)
                report["low_level_designs"].append({
                    "id": lld.id,
                    "epic_id": lld.epic_id,
                    "version": lld.version,
                    "status": lld.status,
                    "based_on_hld": lld.high_level_design_id,
                    "created_by": lld.created_by,
                    "reviewed_by": lld.reviewed_by
                })
            except Exception as e:
                logger.error(f"Error processing LLD: {e}")
        
        return report


    def close(self):
        """Close database connection."""
        if hasattr(self, 'conn'):
            self.conn.close()
            logger.info("Database connection closed")


