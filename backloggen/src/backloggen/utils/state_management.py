from typing import Dict, Any, Optional
import json
import logging
from pydantic import ValidationError

logger = logging.getLogger(__name__)

class StateManager:
    """Manages state with validation for CrewAI workflows"""
    
    @staticmethod
    def serialize_backlog(backlog: ProductBacklog) -> Dict[str, Any]:
        """Safely serialize backlog for CrewAI state"""
        try:
            # Convert to dict, then to JSON string, then back to dict
            backlog_dict = backlog.model_dump()
            
            # For complex nested structures, we need to ensure they're JSON serializable
            def clean_value(value):
                if isinstance(value, (dict, list)):
                    return json.loads(json.dumps(value, default=str))
                return value
            
            # Recursively clean the dict
            def clean_dict(d):
                if isinstance(d, dict):
                    return {k: clean_dict(v) for k, v in d.items()}
                elif isinstance(d, list):
                    return [clean_dict(item) for item in d]
                else:
                    return clean_value(d)
            
            cleaned = clean_dict(backlog_dict)
            
            # Add validation marker
            cleaned["__validated"] = True
            cleaned["__type"] = "ProductBacklog"
            
            return cleaned
            
        except Exception as e:
            logger.error(f"Failed to serialize backlog: {e}")
            raise
    
    @staticmethod
    def deserialize_backlog(state_dict: Dict[str, Any]) -> Optional[ProductBacklog]:
        """Safely deserialize backlog from CrewAI state"""
        try:
            # Check if it's already a ProductBacklog instance
            if isinstance(state_dict, ProductBacklog):
                return state_dict
            
            # Remove any validation markers
            clean_dict = {k: v for k, v in state_dict.items() 
                         if not k.startswith("__")}
            
            # Ensure all nested structures are properly typed
            if "epics" in clean_dict:
                if isinstance(clean_dict["epics"], str):
                    # Try to parse string as JSON
                    try:
                        clean_dict["epics"] = json.loads(clean_dict["epics"])
                    except:
                        # Try to repair
                        clean_dict["epics"] = validate_and_fix_backlog_json(clean_dict["epics"])
                
                # Validate each epic
                for epic in clean_dict.get("epics", []):
                    if "user_stories" in epic and isinstance(epic["user_stories"], str):
                        try:
                            epic["user_stories"] = json.loads(epic["user_stories"])
                        except:
                            epic["user_stories"] = []
            
            return ProductBacklog(**clean_dict)
            
        except ValidationError as ve:
            logger.error(f"Validation error: {ve}")
            # Try to create minimal valid backlog
            return ProductBacklog(
                project_name=state_dict.get("project_name", "Unknown"),
                project_summary=state_dict.get("project_summary", ""),
                epics=[]
            )
        except Exception as e:
            logger.error(f"Failed to deserialize backlog: {e}")
            return None

    @staticmethod
    def extract_agent_output(raw_output: Any) -> Dict[str, Any]:
        """Extract and validate agent output from various formats"""
        
        if isinstance(raw_output, dict):
            return raw_output
        elif isinstance(raw_output, str):
            # Try to parse as JSON
            try:
                return json.loads(raw_output)
            except json.JSONDecodeError:
                # Try to repair
                try:
                    return validate_and_fix_backlog_json(raw_output)
                except:
                    # Extract JSON from text
                    return StateManager._extract_json_from_text(raw_output)
        else:
            logger.warning(f"Unexpected output type: {type(raw_output)}")
            return {}
    
    @staticmethod
    def _extract_json_from_text(text: str) -> Dict[str, Any]:
        """Robust JSON extraction from text"""
        # Look for JSON pattern
        import re
        
        # Pattern to find JSON object
        json_pattern = r'\{[^{}]*\}(?:\s*\{[^{}]*\})*'
        
        # Find all potential JSON objects
        matches = re.findall(json_pattern, text, re.DOTALL)
        
        for match in matches:
            try:
                # Try to parse as single JSON
                return json.loads(match)
            except json.JSONDecodeError:
                # Try with repair
                try:
                    return validate_and_fix_backlog_json(match)
                except:
                    continue
        
        # If no valid JSON found, return empty
        return {}