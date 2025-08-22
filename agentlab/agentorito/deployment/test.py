import argparse
import logging
import sys
sys.path.append('./')

import vertexai
from orito.agent import root_agent
from orito.config import Config
from google.api_core.exceptions import NotFound
from vertexai import agent_engines
#from vertexai.preview.reasoning_engines import AdkApp
from google.oauth2 import service_account


logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

configs = Config()

STAGING_BUCKET = "gs://agent_library"

SERVICE_ACCOUNT_FILE = "./credentialFile.json"
credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)

vertexai.init(
    project=configs.CLOUD_PROJECT,
    location=configs.CLOUD_LOCATION,
    #staging_bucket=STAGING_BUCKET,
    credentials= credentials
)
RESOURCE = "projects/orito-gpahpe/locations/us-central1/reasoningEngines/456789906736283648"

logging.debug("deploying agent to agent engine:")
remote_app = agent_engines.get(RESOURCE)
logger.info(remote_app.resource_name)

logging.debug("testing deployment:")
#session = remote_app.create_session(user_id="123abcd")
#print(session["id"])
for event in remote_app.stream_query(
    user_id="123abcd",
    session_id="7256190153868181504",
    message="HOla como te va!",
):
    if event.get("content", None):
        print(event.get("content").get("parts"))
        print(
            f"Agent deployed successfully under resource name: {remote_app.resource_name}"
        )
