import signal

# Windows patch for signal.SIGHUP
if not hasattr(signal, 'SIGHUP'):
    signal.SIGHUP = 1  # Dummy value for Windows

from crewai.llms.base_llm import BaseLLM
from typing import Optional, List, Dict, Any
from backloggen.utils.logger import get_logger

from backloggen.services.llm_service import LLMService

logger = get_logger(__name__)

class FactoryLLMAdapter(BaseLLM):
    """Adapter to use factory LLM models with CrewAI"""
    
    def __init__(
        self, 
        model_type: str,
        provider_name: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        super().__init__(model=model_type, temperature=temperature)
        
        # Initialize the LLM service
        self.llm_service = LLMService()
        
        # Store configuration
        self.model_type = model_type
        self.provider_name = provider_name
        self.max_tokens = max_tokens
        self.kwargs = kwargs
        
        # Get the model instance
        # Rename to avoid conflict with BaseLLM.model which is a string
        self.internal_model = self.llm_service.get_model(
            model_type=model_type,
            provider_name=provider_name,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        
        logger.info(f"Initialized FactoryLLMAdapter with {model_type}, provider: {provider_name}")

    def call(
        self, 
        messages: List[Dict[str, Any]], 
        tools: Optional[List[Dict[str, Any]]] = None, 
        **kwargs
    ) -> str:
        """Call the LLM with messages in CrewAI format"""
        try:
            # Convert messages to a single prompt
            prompt = self._format_messages_to_prompt(messages)
            
            # Merge instance kwargs with method kwargs
            call_kwargs = {**self.kwargs, **kwargs}
            
            # Add temperature and max_tokens if provided
            if self.temperature is not None:
                call_kwargs['temperature'] = self.temperature
            if self.max_tokens is not None:
                call_kwargs['max_tokens'] = self.max_tokens
                
            # Call the model
            response = self.internal_model.invoke(prompt, **call_kwargs)
            
            # Handle error responses from our factory models
            if isinstance(response, dict) and 'error_status_' in str(response):
                error_msg = f"Model error: {response}"
                logger.error(error_msg)
                return error_msg
                
            return response
            
        except Exception as e:
            logger.error(f"Error in FactoryLLMAdapter call: {str(e)}")
            return f"Error: {str(e)}"

    def _format_messages_to_prompt(self, messages: List[Dict[str, Any]]) -> str:
        """Convert CrewAI message format to a single prompt string"""
        formatted_messages = []
        
        for message in messages:
            role = message.get('role', 'user')
            content = message.get('content', '')
            
            if role == 'system':
                formatted_messages.append(f"System: {content}")
            elif role == 'user':
                formatted_messages.append(f"User: {content}")
            elif role == 'assistant':
                formatted_messages.append(f"Assistant: {content}")
            else:
                formatted_messages.append(f"{role.capitalize()}: {content}")
        
        return "\n\n".join(formatted_messages)

    def stream_call(
        self, 
        messages: List[Dict[str, Any]], 
        tools: Optional[List[Dict[str, Any]]] = None, 
        **kwargs
    ) -> str:
        """Stream call - for now, just use regular call"""
        # Most of our factory models don't support streaming yet
        # So we'll use the regular call method
        logger.warning("Streaming not supported, using regular call")
        return self.call(messages, tools, **kwargs)

    def supports_function_calling(self) -> bool:
        """Check if the model supports function calling"""
        # For now, we return False as our basic adapter converts to text prompt
        # We could enhance this later to check internal_model capabilities
        return False