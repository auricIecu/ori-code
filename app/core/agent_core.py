from datetime import datetime
from google.adk.events import Event
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from app.schemas import RequestResponse, RequestAskInput
from app.utils.logging_config import setup_logger

# from vertexai.preview.reasoning_engines import AdkApp

logger = setup_logger(__name__)


# take input message from whatsapp and save it in the database
class AgentController:

    def __init__(self, agent_engine, agent_name: str):
        self.agent_engine = agent_engine
        self.agent_name = agent_name

    async def ask_2_agent(self, data: RequestAskInput) -> RequestResponse:
        """Generates text using Gemini from Vertex AI."""

        start_time = datetime.now(ZoneInfo("America/Guayaquil"))       
        logger.info(f"▶️ START [{start_time}]")
        
        try:
            
            sessionId = await self._get_session(data.userId, data.sessionId)
            responses = []
            async for event in self.agent_engine.async_stream_query(
                user_id=data.userId,
                session_id=data.sessionId,
                message=data.inputMessage,
            ):
                event: Event = Event(**event)
                
                if event.is_final_response():

                    for part in event.content.parts:
                        logger.info(f"[🤖] Agent response: {part}")
                        if part.text:
                            responses.append(part.text)

            logger.info("[✔️] Agente terminó de pensar.")

            diff_time = datetime.now(tz=ZoneInfo("America/Guayaquil")) - start_time
            logger.info(f"⏹️ FINAL [{diff_time}]")

            return RequestResponse(
                data={"userId": data.userId, "sessionId": sessionId},
                agent_response=responses,
                processing_time=str(diff_time),
                status="success",
                message="Message processed successfully",
            )

        except Exception as e:
            logger.error(f"⚠️ Error processing income message: {str(e)}")
            diff_time = datetime.now(tz=ZoneInfo("America/Guayaquil")) - start_time
            logger.info(f"⏹️ FINAL [{diff_time}]")
            raise RequestResponse(
                data={},
                agent_response=None,
                processing_time=str(diff_time),
                status="error",
                message=str(e),
            )

    async def _get_session(self, userId: str, sessionId: str | None = None) -> str:
        """
        Obtiene la sesión del usuario o crea una nueva si no existe.
        """
        try:
            if not sessionId:
                logger.warning("[⚠️] No session id provided, creating new session")
                session = await self.agent_engine.async_create_session(user_id=userId)
                return session.get("id")

            session = await self.agent_engine.async_get_session(
                session_id=sessionId, user_id=userId
            )

            logger.info(
                f"[✔️] Sesión existente recuperada: id='{session.get('id')}', user_id='{session.get('userId')}'"
            )

            return session.get("id")

        except Exception as e:
            logger.warning(
                f"[⚠️] No se encontro una session activa, se procede a crear una nueva: {e}"
            )
            session = await self.agent_engine.async_create_session(
                user_id=userId,
            )

            logger.info(
                f"[✔️] Nueva sesión creada: id={session.get('id')}, user_id={session.get('userId')}"
            )

            return session.get("id")

    async def delete_session(self, userId: str, sessionId: str) -> bool:
        """
        Elimina la sesión del usuario.
        """
        try:

            await self.agent_engine.async_delete_session(
                user_id=userId, session_id=sessionId
            )
            logger.info(f"[✔️] Sesión eliminada: id={sessionId}, user_id={userId}")
            return True
        except Exception as e:
            logger.error(f"[❌] Error al eliminar la sesión: {e}")
            return False

    async def create_session(self, userId: str) -> str:
        """
        Crea una nueva sesión para el usuario.
        """
        try:
            session = await self.agent_engine.async_create_session(user_id=userId)
            logger.info(
                f"[✔️] Nueva sesión creada: id={session.get('id')}, user_id={userId}"
            )
            # correccion del sessionId
            sessionId = self.agent_name + "_" + session.get("id")
            return sessionId
        except Exception as e:
            logger.error(f"[❌] Error al crear la sesión: {e}")
            raise HTTPException(status_code=500, detail=str(e))
