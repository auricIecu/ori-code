import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Carga las variables de entorno desde el archivo .env (si existe)
# Esto es útil para el desarrollo local. En Cloud Run, las variables se configuran directamente.
load_dotenv()

class Settings(BaseSettings):
    # FastAPI/Uvicorn
    APP_NAME: str = "ORITO WEB APP"
    APP_VERSION: str = "0.1.0"
    API_V_PREFIX: str = "/api/v1"
    DEBUG_MODE: bool # Cambiar a False en producción
    PORT: int = 8000
    MODE: str


    #AGENT
    MODEL_NAME: str   
    #GOOGLE_APPLICATION_CREDENTIALS:str # sacar en produccion y en emulador cloud run
    GOOGLE_GENAI_USE_VERTEXAI: bool 
    #GCS_PROMPTS_BUCKET_NAME: str
    #GCS_IMAGE_BUCKET_NAME: str
    GOOGLE_CLOUD_PROJECT: str
    GOOGLE_CLOUD_LOCATION: str
    #RAG_CORPUS: str
    RESOURCE_AGENT_ENGINE_ORITO: str
    RESOURCE_AGENT_ENGINE_EXPORTACIONES: str
    RESOURCE_AGENT_ENGINE_INVENTARIO: str

    # Para cargar desde .env y priorizar variables de entorno del sistema
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        extra='ignore' # Ignorar variables extra en el .env o en el entorno
    )

settings = Settings()