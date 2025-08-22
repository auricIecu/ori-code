from vertexai.generative_models import (
    SafetySetting,
)
from google.genai import types
import logging
import warnings
from google.adk import Agent
from .config import Config
from .prompts import MAIN_AGENT_INSTRUCTIONS, MAIN_AGENT_DESCRIPTION
from .shared_libraries.callbacks import (
    rate_limit_callback,
    #before_tool,
    #after_tool
)
from .subagents import SupportAgent


warnings.filterwarnings("ignore", category=UserWarning, module=".*pydantic.*")

configs = Config()

# configure logging __name__
logger = logging.getLogger(__name__)


generation_config = {
    "max_output_tokens": 8000,
    "temperature": 1,
    "top_p": 0.95,
}

safety_settings = [
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=SafetySetting.HarmBlockThreshold.OFF,
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=SafetySetting.HarmBlockThreshold.OFF,
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=SafetySetting.HarmBlockThreshold.OFF,
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=SafetySetting.HarmBlockThreshold.OFF,
    ),
]

# Construye el agente
root_agent  = Agent(
    name=configs.agent_settings.name,
    model=configs.agent_settings.model,
    description=MAIN_AGENT_DESCRIPTION,
    instruction=MAIN_AGENT_INSTRUCTIONS,
    sub_agents=[
        SupportAgent
    ],
    generate_content_config=types.GenerateContentConfig(
        temperature=0.8,
        max_output_tokens=500,
    ),
    before_model_callback=rate_limit_callback,
)
 