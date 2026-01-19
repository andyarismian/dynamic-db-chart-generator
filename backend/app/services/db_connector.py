import pymysql
import psycopg2
from psycopg2.extras import RealDictCursor
import oracledb
from typing import List, Dict, Any
from app.models import DatabaseConfig
import os


class DatabaseConnector:
    """
    Database connector for MySQL, PostgreSQL, and Oracle
    """
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
        self.db_type = config.db_type.lower()
        
    def connect(self):
        """Create database connection"""
        try:
            if self.db_type == "mysql":
                self.connection = pymysql.connect(
                    host=self.config.host,
                    port=self.config.port,
                    user=self.config.username,
                    password=self.config.password,
                    database=self.config.database_name,
                    cursorclass=pymysql.cursors.DictCursor,
                    connect_timeout=int(os.getenv("DB_CONNECTION_TIMEOUT", 30))
                )
            elif self.db_type == "postgresql":
                self.connection = psycopg2.connect(
                    host=self.config.host,
                    port=self.config.port,
                    user=self.config.username,
                    password=self.config.password,
                    database=self.config.database_name,
                    connect_timeout=int(os.getenv("DB_CONNECTION_TIMEOUT", 30))
                )
            elif self.db_type == "oracle":
                # Oracle connection string format: username/password@host:port/service_name
                dsn = oracledb.makedsn(
                    self.config.host,
                    self.config.port,
                    service_name=self.config.database_name
                )
                self.connection = oracledb.connect(
                    user=self.config.username,
                    password=self.config.password,
                    dsn=dsn
                )
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
                
            return True
        except Exception as e:
            raise Exception(f"Database connection failed: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test if connection works"""
        try:
            self.connect()
            if self.connection:
                self.close()
                return True
            return False
        except Exception as e:
            raise Exception(f"Connection test failed: {str(e)}")
    
    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results"""
        try:
            self.connect()
            
            if self.db_type == "mysql":
                with self.connection.cursor() as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
            elif self.db_type == "postgresql":
                with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
                    # Convert to list of dicts
                    results = [dict(row) for row in results]
            else:  # oracle
                cursor = self.connection.cursor()
                cursor.execute(sql)
                columns = [self._safe_decode(col[0]).lower() for col in cursor.description]
                results = [
                    {col: self._safe_decode(val) for col, val in zip(columns, row)}
                    for row in cursor.fetchall()
                ]
                cursor.close()
            
            self.close()
            return results
            
        except Exception as e:
            self.close()
            raise Exception(f"Query execution failed: {str(e)}")
    
    def get_tables(self) -> List[str]:
        """Get list of all tables in database"""
        try:
            self.connect()
            
            if self.db_type == "mysql":
                sql = "SHOW TABLES"
                with self.connection.cursor() as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
                    # Extract table names from dict
                    tables = [list(row.values())[0] for row in results]
            elif self.db_type == "postgresql":
                sql = """
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """
                with self.connection.cursor() as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
                    tables = [row[0] for row in results]
            else:  # oracle
                sql = """
                    SELECT table_name 
                    FROM user_tables
                    ORDER BY table_name
                """
                cursor = self.connection.cursor()
                cursor.execute(sql)
                tables = [self._safe_decode(row[0]) for row in cursor.fetchall()]
                cursor.close()
            
            self.close()
            return tables
            
        except Exception as e:
            self.close()
            raise Exception(f"Failed to get tables: {str(e)}")
    
    def get_schema(self, table_name: str) -> List[Dict[str, str]]:
        """Get schema for a specific table"""
        try:
            self.connect()
            
            if self.db_type == "mysql":
                sql = f"DESCRIBE `{table_name}`"
                with self.connection.cursor() as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
                    schema = [
                        {"name": row["Field"], "type": row["Type"]}
                        for row in results
                    ]
            elif self.db_type == "postgresql":
                sql = f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = '{table_name}'
                """
                with self.connection.cursor() as cursor:
                    cursor.execute(sql)
                    results = cursor.fetchall()
                    schema = [
                        {"name": row[0], "type": row[1]}
                        for row in results
                    ]
            else:  # oracle
                sql = f"""
                    SELECT column_name, data_type || 
                           CASE 
                               WHEN data_type IN ('VARCHAR2', 'CHAR') 
                               THEN '(' || data_length || ')' 
                               WHEN data_type = 'NUMBER' AND data_precision IS NOT NULL 
                               THEN '(' || data_precision || 
                                    CASE WHEN data_scale > 0 THEN ',' || data_scale ELSE '' END || ')'
                               ELSE ''
                           END as data_type
                    FROM user_tab_columns 
                    WHERE table_name = UPPER('{table_name}')
                    ORDER BY column_id
                """
                cursor = self.connection.cursor()
                cursor.execute(sql)
                schema = [
                    {"name": self._safe_decode(row[0]), "type": self._safe_decode(row[1])}
                    for row in cursor.fetchall()
                ]
                cursor.close()
            
            self.close()
            return schema
            
        except Exception as e:
            self.close()
            raise Exception(f"Failed to get schema: {str(e)}")
    
    def _safe_decode(self, value):
        """Safely decode value to string, handling encoding issues"""
        if value is None:
            return None
        if isinstance(value, bytes):
            # Try multiple encodings
            for encoding in ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']:
                try:
                    return value.decode(encoding)
                except (UnicodeDecodeError, AttributeError):
                    continue
            # If all fail, decode with errors='replace'
            return value.decode('utf-8', errors='replace')
        return str(value)
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
