# app/api/v1/api.py
from fastapi import APIRouter
from app.api.v1.routes import  AgentRoute # Importa el módulo input_message

# Router principal para la versión 1 de la API
agent_router = APIRouter()

# Incluir los routers específicos de v1/routes/
# Aquí es donde enlazas con tus "CRUDs" o endpoints específicos
agent_router.include_router(
    router=AgentRoute, # Asumiendo que en input_message.py hay un 'router = APIRouter()'
    prefix="/agent",   # El prefijo para los endpoints de input_message
    tags=["Orito Agent"] # Tag para la documentación
)