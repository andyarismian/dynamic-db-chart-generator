from fastapi import APIRouter, HTTPException
from app.models import DatabaseConfig, TestConnectionResponse, ConnectResponse, TablesResponse, SchemaResponse
from app.services.db_connector import DatabaseConnector
from app.services.redis_manager import redis_manager

router = APIRouter()


@router.post("/test-connection", response_model=TestConnectionResponse)
async def test_connection(config: DatabaseConfig):
    """
    Test database connection
    """
    try:
        db = DatabaseConnector(config)
        success = db.test_connection()
        
        if success:
            return TestConnectionResponse(
                success=True,
                message=f"Successfully connected to {config.db_type} database: {config.database_name}"
            )
        else:
            return TestConnectionResponse(
                success=False,
                message="Failed to connect to database"
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/connect", response_model=ConnectResponse)
async def connect_and_save(config: DatabaseConfig):
    """
    Connect to database and save configuration to Redis
    Returns session_id for future requests
    """
    try:
        # Test connection first
        db = DatabaseConnector(config)
        success = db.test_connection()
        
        if not success:
            raise HTTPException(
                status_code=400,
                detail="Failed to connect to database"
            )
        
        # Generate session ID
        session_id = redis_manager.generate_session_id()
        
        # Save config to Redis
        saved = redis_manager.save_db_config(session_id, config)
        
        if not saved:
            raise HTTPException(
                status_code=500,
                detail="Failed to save configuration to Redis"
            )
        
        return ConnectResponse(
            success=True,
            message=f"Successfully connected to {config.db_type} database and saved session",
            session_id=session_id
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/get-tables/{session_id}", response_model=TablesResponse)
async def get_tables(session_id: str):
    """
    Get list of tables in the database using session_id
    """
    try:
        # Get config from Redis
        config = redis_manager.get_db_config(session_id)
        if not config:
            raise HTTPException(
                status_code=404,
                detail="Session not found or expired. Please reconnect to database."
            )
        
        # Refresh TTL
        redis_manager.refresh_ttl(session_id)
        
        db = DatabaseConnector(config)
        tables = db.get_tables()
        return TablesResponse(tables=tables)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/get-schema/{session_id}/{table_name}")
async def get_schema(session_id: str, table_name: str):
    """
    Get schema for a specific table using session_id
    """
    try:
        # Get config from Redis
        config = redis_manager.get_db_config(session_id)
        if not config:
            raise HTTPException(
                status_code=404,
                detail="Session not found or expired. Please reconnect to database."
            )
        
        # Refresh TTL
        redis_manager.refresh_ttl(session_id)
        
        db = DatabaseConnector(config)
        schema = db.get_schema(table_name)
        return SchemaResponse(columns=schema)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/disconnect/{session_id}")
async def disconnect(session_id: str):
    """
    Disconnect and remove session from Redis
    """
    try:
        deleted = redis_manager.delete_db_config(session_id)
        if deleted:
            return {"success": True, "message": "Session disconnected successfully"}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
