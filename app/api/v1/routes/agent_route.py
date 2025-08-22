from fastapi import APIRouter, HTTPException, Depends
from app.schemas import (
    RequestResponse,
    RequestAskInput,
    RequestCreateSession,
    RequestDeleteSession,
)
from app.core import AgentController
from app.dependencies.get_agent import (
    get_exportaciones_agent,
    get_inventario_agent,
    get_orito_agent,
)
from app.utils.logging_config import setup_logger
from vertexai.agent_engines import AgentEngine

logger = setup_logger(__name__)

AgentRoute = APIRouter()


@AgentRoute.post("/ask", response_model=RequestResponse)
async def ask_2_agent(
    request: RequestAskInput,
    agent_orito=Depends(get_orito_agent),
    agent_inventario=Depends(get_inventario_agent),
    agent_exportaciones=Depends(get_exportaciones_agent),
):
    """
    Endpoint para procesar mensajes entrantes
    Delega toda la lógica al MessageProcessor (core)
    """
    try:
        
        # split data from sessionId
        agent_name = request.sessionId.split("_")[0]
        sessionId = request.sessionId.split("_")[1]
        # set sessionId in request
        request.sessionId = sessionId
        
        agentController = None

        if agent_name == "orito":
            agentController = AgentController(agent_orito, agent_name)
        elif agent_name == "inventario":
            agentController = AgentController(agent_inventario, agent_name)
        elif agent_name == "exportaciones":
            agentController = AgentController(agent_exportaciones, agent_name)
        else:
            raise HTTPException(status_code=400, detail="Invalid agent name")
        
        message_response = await agentController.ask_2_agent(request)

        return message_response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@AgentRoute.post("/create_session", response_model=RequestResponse)
async def process_income_flowdata(
    data: RequestCreateSession,
    agent_orito=Depends(get_orito_agent),
    agent_inventario=Depends(get_inventario_agent),
    agent_exportaciones=Depends(get_exportaciones_agent),
):
    """
    Create a new session for the user.

    """
    try:
        agentController = None

        if data.agent_name == "orito":
            agentController = AgentController(agent_orito, data.agent_name)
        elif data.agent_name == "inventario":
            agentController = AgentController(agent_inventario, data.agent_name)
        elif data.agent_name == "exportaciones":
            agentController = AgentController(agent_exportaciones, data.agent_name)
        else:
            raise HTTPException(status_code=400, detail="Invalid agent name")
        
        sessionId = await agentController.create_session(data.userId)

        return RequestResponse(
            data={"sessionId": sessionId, "userId": data.userId},
            agent_response=None,
            processing_time="0s",
            status="success",
            message="Session created successfully",
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@AgentRoute.post("/delete_session", response_model=RequestResponse)
async def process_income_flowdata(
    data: RequestDeleteSession,
    agent_orito=Depends(get_orito_agent),
    agent_inventario=Depends(get_inventario_agent),
    agent_exportaciones=Depends(get_exportaciones_agent),
):
    """
    Delete a session for the user.
    """
    try:
        agent_name = data.sessionId.split("_")[0]
        sessionId = data.sessionId.split("_")[1]
        # set sessionId in request
        data.sessionId = sessionId
        
        agentController = None

        if agent_name == "orito":
            agentController = AgentController(agent_orito, agent_name)
        elif agent_name == "inventario":
            agentController = AgentController(agent_inventario, agent_name)
        elif agent_name == "exportaciones":
            agentController = AgentController(agent_exportaciones, agent_name)
        else:
            raise HTTPException(status_code=400, detail="Invalid agent name")

        is_deleted = await agentController.delete_session(data.userId, data.sessionId)

        return RequestResponse(
            data={
                "userId": data.userId,
                "sessionId": data.sessionId,
                "deleted": is_deleted,
            },
            agent_response=None,
            processing_time="0s",
            status="success" if is_deleted else "error",
            message=(
                "Session deleted successfully" if is_deleted else "Session not found"
            ),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
