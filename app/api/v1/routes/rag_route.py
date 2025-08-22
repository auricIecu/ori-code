from fastapi import APIRouter, HTTPException, Depends
from app.core import RagCorpusManager
from app.schemas import RequestResponse, RequestCreateCorpus, RequestUploadFileCorpus
from app.utils.logging_config import setup_logger
from vertexai import rag

logger = setup_logger(__name__)


RagRoute = APIRouter()


@RagRoute.post("/create_corpus", response_model=RequestResponse)
def create_corpus(data: RequestCreateCorpus):
    """
    Endpoint para crear un corpus
    """
    try:

        ragController = RagCorpusManager()

        rag_corpus = ragController.create_or_get_corpus(data.corpus_name)
        return RequestResponse(
            data={"corpus_name": data.corpus_name},
            agent_response=None,
            processing_time="0s",
            status="success",
            message="Corpus created or retrieved successfully",
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@RagRoute.post("/upload", response_model=RequestResponse)
def upload_file_to_corpus(data: RequestUploadFileCorpus):
    """
    Endpoint para subir archivos al corpus
    """
    logger.info(f"Uploading to corpus...")
    try:

        ragController = RagCorpusManager()

        rag_corpus = ragController.upload_file_to_corpus(data)

        if not rag_corpus:
            logger.error(f"Error uploading files to corpus.")
            return RequestResponse(
                data={},
                agent_response=None,
                processing_time="0s",
                status="error",
                message="Error uploading file",
            )


        return RequestResponse(
            data={"corpus_name": data.corpus_name, "storage_url": data.storage_url},
            agent_response=None,
            processing_time="0s",
            status="success",
            message="Files from source provided uploaded.",
        )

    except Exception as e:
        logger.error(f"Error uploading file {data.display_name}: {e}")
        return RequestResponse(
            data={},
            agent_response=None,
            processing_time="0s",
            status="error",
            message=str(e),
        )





@RagRoute.get("/files", response_model=RequestResponse)
async def get_list_copursfile(corpus_name: str):
    """
    Endpoint para obtener la lista de archivos del corpus.
    """
    try:
        
        logger.info(f"Listing files for corpus: {corpus_name}")
        ragController = RagCorpusManager()

        list_files = ragController.list_corpus_files(corpus_name)
        if not list_files:
            return HTTPException(status_code=404, detail="No files found in corpus")
        
        logger.info(f"Files found in corpus {corpus_name}: {list_files}")
        
        return RequestResponse(
            data={"corpus_name": corpus_name, "list_files": list_files},
            agent_response=None,
            processing_time="0s",
            status="success",
            message=f"List files retrieved for {corpus_name}",
        )

    except Exception as e:
        return HTTPException(status_code=500, detail=str(e))
