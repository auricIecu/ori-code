from vertexai import rag
from datetime import datetime
from zoneinfo import ZoneInfo
from app.utils.logging_config import setup_logger
from app.config import settings
from fastapi import HTTPException
from app.schemas import RequestUploadFileCorpus
from typing import List



logger = setup_logger(__name__)


class RagCorpusManager:
    def __init__(self):
        return

    def create_or_get_corpus(
        self, corpus_name: str, description: str | None = None
    ) -> rag.RagCorpus:
        """Creates a new corpus or retrieves an existing one."""
        embedding_model_config = rag.RagEmbeddingModelConfig(
            vertex_prediction_endpoint=rag.VertexPredictionEndpoint(
                publisher_model="publishers/google/models/text-embedding-005"
            )
        )
        existing_corpora = list(rag.list_corpora())

        corpus = None

        for existing_corpus in existing_corpora:
            if existing_corpus.display_name == corpus_name:
                corpus = existing_corpus
                logger.info(
                    f"[✔️]Found existing corpus with display name '{corpus_name}'"
                )
                break

        if corpus is None:
            corpus = rag.create_corpus(
                display_name=corpus_name,
                description=description,
                backend_config=rag.RagVectorDbConfig(
                    rag_embedding_model_config=embedding_model_config
                ),
            )
            logger.info(f"[✔️] Created new corpus with display name '{corpus_name}'")
        return corpus

    def upload_file_to_corpus(
        self,
        data: RequestUploadFileCorpus,
    ) -> rag.RagFile | None:
        """Uploads a PDF file to the specified corpus."""
        logger.info(f"Uploading files to corpus...")
        start_time = datetime.now(ZoneInfo("America/Guayaquil"))

        logger.info(f"▶️ START [{start_time}]")
        
        try:
            transformation_config = rag.TransformationConfig(
                chunking_config=rag.ChunkingConfig(
                    chunk_size=1024,
                    chunk_overlap=200,
                ),
            )
            
            rag_file = rag.import_files(
                corpus_name=data.corpus_name,
                paths=data.storage_url,
                transformation_config=transformation_config,
            )
            print(f"Files uploaded successfully to corpus {data.corpus_name}")
            
            logger.info(f"[✔️] Successfully uploaded {len(data.storage_url)} files to corpus")
            
            return rag_file
        
        except Exception as e:
            logger.error(f"[❌] Error uploading files: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Error uploading files to corpus: {str(e)}",
            )

    
    def list_corpus_files(self, corpus_name: str) -> List[str]:
        """Lists files in the specified corpus."""
        try:
            logger.info(f"Listing files for corpus: {corpus_name}")
            
            files = list(rag.list_files(corpus_name=corpus_name))
            logger.info(f"Total files in corpus: {len(files)}")
            list_files = []
            
            for file in files:
                logger.info(f"File: {file.display_name} - {file.name}")
                list_files.append(file.display_name)
        
            return list_files
        except Exception as e:
            logger.error(f"Error listing files for corpus {corpus_name}: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Error listing files for corpus {corpus_name}: {str(e)}",
            )

