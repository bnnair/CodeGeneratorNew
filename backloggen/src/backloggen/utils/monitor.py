from crewai import Agent, Task, Crew, Process
from typing import Dict, Any
from datetime import datetime



# 1. Define a single, robust step callback function
def agent_thought_monitor(step_output: Dict[str, Any]) -> None:
    """
    Monitors and prints every step of an agent's execution.
    This is the single solution for seeing what the agent is thinking.
    """
    print(f"inside agent_thought_monitor")
    print(f"step_output: {step_output}")
