# app/api/v1/api.py
from fastapi import APIRouter
from .routes import RagRoute  # Importa el módulo input_message

# Router principal para la versión 1 de la API
rag_router = APIRouter()

# Incluir los routers específicos de v1/routes/
# Aquí es donde enlazas con tus "CRUDs" o endpoints específicos
rag_router.include_router(
    router=RagRoute, # Asumiendo que en input_message.py hay un 'router = APIRouter()'
    prefix="/rag",   # El prefijo para los endpoints de input_message
    tags=["RAG route"] # Tag para la documentación
)