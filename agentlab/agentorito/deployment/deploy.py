import argparse
import logging
import sys

sys.path.append("./")

import vertexai
from exportaciones.agent import root_agent
from exportaciones.config import Config
from google.api_core.exceptions import NotFound
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp
from google.oauth2 import service_account


logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

configs = Config()

STAGING_BUCKET = "gs://agent_library"

SERVICE_ACCOUNT_FILE = "./credentialFile.json"
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE
)

vertexai.init(
    project=configs.CLOUD_PROJECT,
    location=configs.CLOUD_LOCATION,
    staging_bucket=STAGING_BUCKET,
    credentials=credentials,
)


logger.info("deploying app...")
app = AdkApp(agent=root_agent, enable_tracing=False)

logging.debug("deploying agent to agent engine:")

remote_app = agent_engines.create(
#remote_app = agent_engines.update(
    #resource_name="projects/orito-gpahpe/locations/us-central1/reasoningEngines/456789906736283648",
    agent_engine=app,
    display_name="Orito Exportaciones Agent 2.5 flex",
    description="Agente orito exportaciones flex",
    requirements=[
        "google-adk>=1.7.0",
        "google-cloud-aiplatform[agent_engines]>=1.91.0",
        "pydantic>=2.10.2",
        "pydantic-settings>=2.8.1",
        "jsonschema>=4.23.0",
        "cloudpickle>=3.1.1",
        "llama_index>=0.12.0",
        "tabulate>=0.9.0",
    ],
    extra_packages=["exportaciones"],
    # env_vars= {
    # "AGENT_MAIN_AGENT__name": "Agente_ORITO",
    # "AGENT_VERSION":"0.1.0"
    # "CLOUD_SQL_CREDENTIALS_SECRET": {"secret": "SECRET_ID", "version": "SECRET_VERSION_ID"},
    # }
)
logger.info(remote_app.resource_name)

logging.debug("testing deployment:")
session = remote_app.create_session(user_id="123abcd")
for event in remote_app.stream_query(
    user_id="123abcd",
    session_id=session["id"],
    message="HOla como estas que sabes!",
):
    if event.get("content", None):
        print(
            f"Agent deployed successfully under resource name: {remote_app.resource_name}"
        )
