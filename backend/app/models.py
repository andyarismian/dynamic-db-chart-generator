from pydantic import BaseModel
from typing import Optional, List, Any


class DatabaseConfig(BaseModel):
    """Database configuration model"""
    db_type: str  # 'mysql', 'postgresql', or 'oracle'
    host: str
    port: int
    username: str
    password: str
    database_name: str


class ChatMessage(BaseModel):
    """Chat message model"""
    message: str
    session_id: str  # Required for retrieving DB config from Redis


class ChatResponse(BaseModel):
    """Chat response model"""
    response: str
    chart_data: Optional[dict] = None
    table_data: Optional[dict] = None
    query_type: str  # 'chart', 'table', 'question', 'error'
    sql_query: Optional[str] = None


class TestConnectionResponse(BaseModel):
    """Test connection response"""
    success: bool
    message: str


class ConnectResponse(BaseModel):
    """Connect and save to Redis response"""
    success: bool
    message: str
    session_id: str


class TablesResponse(BaseModel):
    """Get tables response"""
    tables: List[str]


class SchemaResponse(BaseModel):
    """Get schema response"""
    columns: List[dict]  # [{"name": "id", "type": "int"}, ...]
