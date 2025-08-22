from typing import Optional, Dict, Any, List, Literal, TypedDict

class RequestResponse(TypedDict):
    """Schema for response requests"""
    data: Dict[str, Any] 
    agent_response: Optional[str | List[str]] = None
    processing_time: str
    status: Literal["success", "error"]
    message: Optional[str] = None

