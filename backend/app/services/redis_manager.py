import redis
import json
import os
from typing import Optional
from app.models import DatabaseConfig
import uuid


class RedisManager:
    """
    Redis manager for storing and retrieving database configurations
    Supports multiple database connections with session management
    """
    
    def __init__(self):
        """Initialize Redis connection"""
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", 6379))
        redis_db = int(os.getenv("REDIS_DB", 0))
        redis_password = os.getenv("REDIS_PASSWORD", None)
        
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            password=redis_password,
            decode_responses=True
        )
        
        # Default TTL for database configs (1 hour)
        self.default_ttl = int(os.getenv("DB_CONFIG_TTL", 3600))
    
    def generate_session_id(self) -> str:
        """Generate unique session ID"""
        return str(uuid.uuid4())
    
    def save_db_config(self, session_id: str, config: DatabaseConfig, ttl: Optional[int] = None) -> bool:
        """
        Save database configuration to Redis
        
        Args:
            session_id: Unique session identifier
            config: DatabaseConfig object
            ttl: Time to live in seconds (default: 1 hour)
        
        Returns:
            bool: True if successful
        """
        try:
            # Convert config to dict
            config_dict = config.model_dump()
            
            # Store in Redis with TTL
            key = f"db_config:{session_id}"
            ttl_value = ttl or self.default_ttl
            
            self.redis_client.setex(
                key,
                ttl_value,
                json.dumps(config_dict)
            )
            
            return True
        except Exception as e:
            print(f"Error saving config to Redis: {str(e)}")
            return False
    
    def get_db_config(self, session_id: str) -> Optional[DatabaseConfig]:
        """
        Get database configuration from Redis
        
        Args:
            session_id: Unique session identifier
        
        Returns:
            DatabaseConfig object or None if not found
        """
        try:
            key = f"db_config:{session_id}"
            config_json = self.redis_client.get(key)
            
            if config_json:
                config_dict = json.loads(config_json)
                return DatabaseConfig(**config_dict)
            
            return None
        except Exception as e:
            print(f"Error retrieving config from Redis: {str(e)}")
            return None
    
    def delete_db_config(self, session_id: str) -> bool:
        """
        Delete database configuration from Redis
        
        Args:
            session_id: Unique session identifier
        
        Returns:
            bool: True if successful
        """
        try:
            key = f"db_config:{session_id}"
            self.redis_client.delete(key)
            return True
        except Exception as e:
            print(f"Error deleting config from Redis: {str(e)}")
            return False
    
    def refresh_ttl(self, session_id: str, ttl: Optional[int] = None) -> bool:
        """
        Refresh TTL for a database configuration
        
        Args:
            session_id: Unique session identifier
            ttl: New TTL in seconds (default: 1 hour)
        
        Returns:
            bool: True if successful
        """
        try:
            key = f"db_config:{session_id}"
            ttl_value = ttl or self.default_ttl
            return self.redis_client.expire(key, ttl_value)
        except Exception as e:
            print(f"Error refreshing TTL: {str(e)}")
            return False
    
    def get_all_sessions(self) -> list:
        """
        Get all active session IDs
        
        Returns:
            List of session IDs
        """
        try:
            keys = self.redis_client.keys("db_config:*")
            return [key.replace("db_config:", "") for key in keys]
        except Exception as e:
            print(f"Error getting all sessions: {str(e)}")
            return []
    
    def is_connected(self) -> bool:
        """Check if Redis is connected"""
        try:
            return self.redis_client.ping()
        except:
            return False


# Singleton instance
redis_manager = RedisManager()
