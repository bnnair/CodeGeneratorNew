# scripts/main.py - This is now outside the package
import sys
import os   
from pathlib import Path    
# Add src to path
print(Path(__file__).parent.parent)
print(os.path.join(Path(__file__).parent.parent, 'src'))
sys.path.insert(0, os.path.join(Path(__file__).parent.parent, 'src'))

from backloggen.utils.logger import get_logger
from backloggen.services.llm_service import LLMService


logger = get_logger(__name__)

def main():
    service = LLMService()
    # Your application logic


    # Simple usage
    response = service.invoke_model(
        model_type="nex-agi",
        provider_name="openrouter",
        prompt="explain the stock market situation in india today.",
        temperature=0.7
    )

    logger.info(response)
    # With specific provider
    response = service.invoke_model(
        model_type="nex-agi",
        provider_name="openrouter",
        prompt="Explain quantum computing",
       
    )
    logger.info(response)
    # Get model instance for multiple calls
    # model = service.get_model("mistral")
    # response1 = model.invoke("calculate the distance of moon from the earth")
    # logger.info(response1)
    # response2 = model.invoke("where did the cricket world cup 2023 take place?")
    # logger.info(response2)

    # # Check available models
    # available_models = service.get_available_models()
    # print(available_models)
    # # Health check
    # is_healthy = service.health_check("deepseek")




if __name__ == "__main__":
    main()