from google.adk.agents import LlmAgent
from exportaciones.config import Config
from exportaciones.prompts import SUPPORT_AGENT_DESCRIPTION, SUPPORT_AGENT_INSTRUCTIONS
from vertexai import rag
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
import warnings


warnings.filterwarnings("ignore", category=UserWarning, module=".*pydantic.*")

configs = Config()

# 1. La definición de las tools puede seguir siendo global y síncrona
ask_vertex_retrieval = VertexAiRagRetrieval(
    name="retrieve_rag_documentation",
    description=(
        "Use this tool to retrieve documentation and reference materials for the question from the RAG corpus,"
    ),
    rag_resources=[
        rag.RagResource(
            rag_corpus=configs.RAG_CORPUS
        )
    ],
    similarity_top_k=10,
    vector_distance_threshold=0.6,
)

SupportAgent = LlmAgent(
    name="SupportAgent",
    model=configs.agent_settings.model,
    description=SUPPORT_AGENT_DESCRIPTION,
    instruction=SUPPORT_AGENT_INSTRUCTIONS,
    tools=[ask_vertex_retrieval],
)
    

