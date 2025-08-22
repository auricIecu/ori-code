from contextlib import asynccontextmanager
from app.config import settings
from fastapi import FastAPI

# Importarás tus routers aquí
from app.api.v1 import rag_router, agent_router

from app.utils.logging_config import setup_logger
import vertexai
from vertexai import agent_engines


logger = setup_logger(__name__)


# --- Event Handlers (Opcional) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize the application
    logger.info("Starting application...")
    # init vertexai with the project and location from settings
    STAGING_BUCKET = "gs://agent_library"

    vertexai.init(
        project=settings.GOOGLE_CLOUD_PROJECT,
        location=settings.GOOGLE_CLOUD_LOCATION,
        staging_bucket=STAGING_BUCKET,
    )

    agent_engine_orito = agent_engines.get(settings.RESOURCE_AGENT_ENGINE_ORITO)
    agent_engine_inventario = agent_engines.get(settings.RESOURCE_AGENT_ENGINE_INVENTARIO)
    agent_engine_exportaciones = agent_engines.get(settings.RESOURCE_AGENT_ENGINE_EXPORTACIONES)
    app.state.agent_orito = agent_engine_orito
    app.state.agent_inventario = agent_engine_inventario
    app.state.agent_exportaciones = agent_engine_exportaciones

    # Load the ML model
    yield
    # Clean up the ML models and release the resources
    logger.info("Shutting down application...")
    if hasattr(app.state, "agent_engine"):
        # app.state.main_agent = None
        logger.info("Agent engine closed.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG_MODE,
    lifespan=lifespan,
    # Puedes agregar más metadatos aquí: description, contact, license_info, etc.
)

# --- Routers ---
# Incluye el router del webhook de WhatsApp
app.include_router(rag_router, prefix=settings.API_V_PREFIX, tags=["RAG route"])
app.include_router(agent_router, prefix=settings.API_V_PREFIX, tags=["Orito Agent"])
# Puedes añadir más routers aquí


# --- Root Endpoint (para verificar que la app está viva) ---
@app.get("/", tags=["Root"])
async def read_root():
    return {"message": f"Bienvenido a {settings.APP_NAME} v{settings.APP_VERSION}"}


# --- Para ejecutar localmente con Uvicorn (solo para desarrollo) ---
# if __name__ == "__main__":
#    # El host 0.0.0.0 es importante para Docker y accesibilidad en la red local
#    # El puerto 8000 es un puerto común para desarrollo
#    # reload=True recarga automáticamente el servidor cuando cambias el código
#    uvicorn.run("app:app", host="0.0.0.0", port=settings.PORT, reload=settings.DEBUG_MODE)
