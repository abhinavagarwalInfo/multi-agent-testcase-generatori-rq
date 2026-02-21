"""
Base agent class for all agents in the multi-agent system
"""
from abc import ABC, abstractmethod
from typing import Any, Optional
from loguru import logger
from app.models.schemas import AgentContext
import asyncio


class BaseAgent(ABC):
    """Abstract base class for all agents"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logger.bind(agent=name)
    
    @abstractmethod
    async def execute(self, context: AgentContext) -> AgentContext:
        """
        Execute the agent's main logic
        
        Args:
            context: Current agent context
            
        Returns:
            Updated agent context
        """
        pass
    
    async def pre_execute(self, context: AgentContext) -> None:
        """Hook called before execute"""
        self.logger.info(f"Starting execution for session {context.session_id}")
        context.current_agent = self.name
    
    async def post_execute(self, context: AgentContext) -> None:
        """Hook called after execute"""
        self.logger.info(f"Completed execution for session {context.session_id}")
    
    async def run(self, context: AgentContext) -> AgentContext:
        """
        Run the agent with pre/post hooks
        
        Args:
            context: Current agent context
            
        Returns:
            Updated agent context
        """
        try:
            await self.pre_execute(context)
            updated_context = await self.execute(context)
            await self.post_execute(updated_context)
            return updated_context
        except Exception as e:
            self.logger.error(f"Error in agent {self.name}: {str(e)}")
            raise
    
    def validate_context(self, context: AgentContext, required_fields: list) -> None:
        """
        Validate that required fields exist in context
        
        Args:
            context: Agent context to validate
            required_fields: List of required field names
            
        Raises:
            ValueError: If required fields are missing
        """
        missing_fields = []
        for field in required_fields:
            if not hasattr(context, field) or getattr(context, field) is None:
                missing_fields.append(field)
        
        if missing_fields:
            raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")


class AgentRegistry:
    """Registry for managing agents"""
    
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}
    
    def register(self, agent: BaseAgent) -> None:
        """Register an agent"""
        self._agents[agent.name] = agent
        logger.info(f"Registered agent: {agent.name}")
    
    def get(self, name: str) -> Optional[BaseAgent]:
        """Get an agent by name"""
        return self._agents.get(name)
    
    def list_agents(self) -> list[str]:
        """List all registered agent names"""
        return list(self._agents.keys())


# Global agent registry
agent_registry = AgentRegistry()
