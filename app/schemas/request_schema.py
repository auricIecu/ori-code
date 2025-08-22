from pydantic import BaseModel
from typing import List

class RequestAskInput(BaseModel):
    """Schema for input ask 2 agent requests"""
    userId: str
    inputMessage: str
    sessionId: str | None = None

class RequestCreateSession(BaseModel):
    """Schema for input create session requests"""
    userId: str
    agent_name: str

class RequestDeleteSession(BaseModel):
    """Schema for input delete session requests"""
    userId: str
    sessionId: str

class RequestCreateCorpus(BaseModel):
    """Schema for input create corpus requests"""
    corpus_name: str
    
class RequestUploadFileCorpus(BaseModel):
    """Schema for input upload file to corpus requests"""
    corpus_name: str
    storage_url: List[str]