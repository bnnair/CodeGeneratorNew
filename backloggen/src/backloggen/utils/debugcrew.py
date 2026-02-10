# main.py - Enhanced with step callbacks
from crewai import Agent, Task, Crew, Process
from crewai.project import CrewBase, agent, task, crew
import yaml
from backloggen.utils.monitor import ToolUsageMonitor
from pathlib import Path
import os

parent_path = Path(__file__).parent.parent

# Load your YAML configs
with open(os.path.join(parent_path, 'config/agents.yaml'), 'r') as f:
    agents_config = yaml.safe_load(f)

with open(os.path.join(parent_path, 'config/tasks.yaml'), 'r') as f:
    tasks_config = yaml.safe_load(f)

@crew
class DebugCrew(CrewBase):
    
    def __init__(self):
        super().__init__()
        self.monitors = {}
    
    def create_monitored_agent(self, agent_key, config):
        """Create agent with step callback monitoring"""
        monitor = ToolUsageMonitor(agent_key)
        self.monitors[agent_key] = monitor
        
        # Get tools for this agent
        tools = []
        if agent_key == 'requirement_analyst':
            tools = [SaveRequirementDocTool()]
        elif agent_key == 'backlog_creator_agent':
            tools = [SaveBacklogTool()]


        # ... add other agents
        
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True,
            step_callback=monitor,  # Attach the monitor
            tools=tools,
            max_iter=config.get('max_iter', 5),
            allow_delegation=False
        )
    
    @agent
    def requirement_analyst(self):
        return self.create_monitored_agent(
            'requirement_analyst',
            agents_config['requirement_analyst']
        )
    
    @agent
    def backlog_creator_agent(self):
        return self.create_monitored_agent(
            'backlog_creator_agent', 
            agents_config['backlog_creator_agent']
        )
    
    # ... other agents
    
    def print_all_reports(self):
        """Print debug reports for all agents"""
        print("\n" + "="*80)
        print("📊 COMPREHENSIVE DEBUG REPORT")
        print("="*80)
        
        for agent_key, monitor in self.monitors.items():
            monitor.print_final_report()
            
        # Find agents that didn't use tools
        problem_agents = []
        for agent_key, monitor in self.monitors.items():
            if monitor.tool_attempts == 0:
                problem_agents.append(agent_key)
        
        if problem_agents:
            print(f"\n🚨 AGENTS NOT USING TOOLS: {problem_agents}")
            print("   Check their task descriptions and tool assignments!")