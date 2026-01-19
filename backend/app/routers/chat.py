from fastapi import APIRouter, HTTPException, Body
from app.models import ChatMessage, ChatResponse, DatabaseConfig
from app.services.db_connector import DatabaseConnector
from app.services.query_analyzer import QueryAnalyzer
from app.services.chart_generator import ChartGenerator
from app.services.redis_manager import redis_manager
import os

router = APIRouter()

# Initialize services
query_analyzer = QueryAnalyzer()
chart_generator = ChartGenerator()


@router.post("/message", response_model=ChatResponse)
async def process_message(message: ChatMessage):
    """
    Process chat message and return response with chart/table data
    Uses session_id to retrieve database config from Redis
    """
    try:
        # Get database config from Redis
        db_config = redis_manager.get_db_config(message.session_id)
        if not db_config:
            return ChatResponse(
                response="Session tidak ditemukan atau sudah expired. Silakan reconnect ke database.",
                query_type="error"
            )
        
        # Refresh TTL
        redis_manager.refresh_ttl(message.session_id)
        
        # Connect to database
        db = DatabaseConnector(db_config)
        
        # Check for special commands
        message_lower = message.message.lower().strip()
        
        # Command: list table
        if any(keyword in message_lower for keyword in ['list table', 'daftar tabel', 'show tables', 'tampilkan tabel', 'tampilkan seluruh table', 'semua tabel', 'semua table', 'lihat tabel', 'lihat table']):
            tables = db.get_tables()
            if not tables:
                return ChatResponse(
                    response="Tidak ada tabel yang ditemukan di database.",
                    query_type="text"
                )
            
            table_list = "\n".join([f"- {table}" for table in tables])
            response_text = f"Daftar tabel di database:\n{table_list}\n\nGunakan 'detail table [nama_tabel]' untuk melihat struktur tabel."
            
            return ChatResponse(
                response=response_text,
                query_type="text"
            )
        
        # Command: detail table [table_name]
        if any(keyword in message_lower for keyword in ['detail table', 'struktur tabel', 'describe table', 'schema table']):
            # Extract table name
            import re
            patterns = [
                r'detail\s+table\s+(\w+)',
                r'struktur\s+tabel\s+(\w+)',
                r'describe\s+table\s+(\w+)',
                r'schema\s+table\s+(\w+)',
                r'detail\s+(\w+)',
                r'struktur\s+(\w+)'
            ]
            
            table_name = None
            for pattern in patterns:
                match = re.search(pattern, message_lower)
                if match:
                    table_name = match.group(1)
                    break
            
            if not table_name:
                # If no table name provided, show list of tables
                tables = db.get_tables()
                table_list = "\n".join([f"- {table}" for table in tables])
                return ChatResponse(
                    response=f"Silakan sebutkan nama tabel. Tabel yang tersedia:\n{table_list}\n\nContoh: 'detail table users'",
                    query_type="text"
                )
            
            # Check if table exists
            tables = db.get_tables()
            if table_name not in tables:
                # Try case-insensitive match
                matching_tables = [t for t in tables if t.lower() == table_name]
                if matching_tables:
                    table_name = matching_tables[0]
                else:
                    return ChatResponse(
                        response=f"Tabel '{table_name}' tidak ditemukan. Tabel yang tersedia: {', '.join(tables)}",
                        query_type="text"
                    )
            
            # Get schema
            schema = db.get_schema(table_name)
            if not schema:
                return ChatResponse(
                    response=f"Tidak dapat mengambil struktur tabel '{table_name}'.",
                    query_type="text"
                )
            
            # Format schema as table data
            table_data = {
                "columns": ["Field", "Type"],
                "rows": [[field["name"], field["type"]] for field in schema]
            }
            
            response_text = f"Struktur tabel '{table_name}' ({len(schema)} kolom):"
            
            return ChatResponse(
                response=response_text,
                table_data=table_data,
                query_type="table"
            )
        
        # Analyze user message
        intent = query_analyzer.analyze_intent(message.message)
        
        # Get database schema for context
        tables = db.get_tables()
        schema_info = {}
        for table in tables:
            schema_info[table] = db.get_schema(table)
        
        # Handle SCHEMA intent (structure query)
        if intent.get("type") == "schema":
            # Extract table name from message
            table_name = None
            for table in schema_info.keys():
                if table.lower() in message.message.lower():
                    table_name = table
                    break
            
            if not table_name:
                # Try fuzzy match
                from difflib import get_close_matches
                words = message.message.split()
                for word in words:
                    matches = get_close_matches(word.lower(), [t.lower() for t in schema_info.keys()], n=1, cutoff=0.6)
                    if matches:
                        for table in schema_info.keys():
                            if table.lower() == matches[0]:
                                table_name = table
                                break
                    if table_name:
                        break
            
            if not table_name:
                table_list = "\n".join([f"- {table}" for table in tables])
                return ChatResponse(
                    response=f"Silakan sebutkan nama tabel. Tabel yang tersedia:\n{table_list}",
                    query_type="text"
                )
            
            # Get schema
            schema = schema_info.get(table_name, [])
            if not schema:
                return ChatResponse(
                    response=f"Tidak dapat mengambil struktur tabel '{table_name}'.",
                    query_type="text"
                )
            
            # Format schema as table data
            table_data = {
                "columns": ["Field", "Type"],
                "rows": [[field["name"], field["type"]] for field in schema]
            }
            
            response_text = f"Struktur tabel '{table_name}' ({len(schema)} kolom):"
            
            return ChatResponse(
                response=response_text,
                table_data=table_data,
                query_type="table"
            )
        
        # Handle LIST intent (list tables)
        if intent.get("type") == "list":
            table_list = "\n".join([f"- {table}" for table in tables])
            response_text = f"Daftar tabel di database:\n{table_list}\n\nGunakan 'tampilkan struktur table [nama_tabel]' untuk melihat struktur tabel."
            
            return ChatResponse(
                response=response_text,
                query_type="text"
            )
        
        # Generate SQL query
        sql_query = query_analyzer.generate_sql(
            message.message,
            intent,
            schema_info,
            db_type=db_config.db_type
        )
        
        print(f"[DEBUG] Generated SQL: {sql_query}")
        
        if not sql_query:
            # Check if this is because table was not detected
            attempted_table = getattr(query_analyzer, 'last_attempted_table', None)
            attempted_field = getattr(query_analyzer, 'last_attempted_field', None)
            
            error_msg = ""
            if attempted_table:
                error_msg = f"❌ Saya tidak mengenali tabel '{attempted_table}'.\n\n"
            elif attempted_field:
                error_msg = f"❌ Saya tidak mengenali kolom/field '{attempted_field}' pada tabel yang dimaksud.\n\n"
            else:
                error_msg = "Saya tidak dapat mendeteksi nama tabel dari pertanyaan Anda.\n\n"
            
            tables_list = "\n".join([f"- {table}" for table in tables])
            return ChatResponse(
                response=f"{error_msg}📋 Tabel yang tersedia:\n{tables_list}\n\n💡 Contoh:\n- 'tampilkan data dari tabel users'\n- 'lihat data du_pengguna'\n- 'buatkan pie chart untuk kategori dari tabel produk'",
                query_type="text"
            )
        
        # Execute query
        print(f"[DEBUG] Executing SQL: {sql_query}")
        results = db.execute_query(sql_query)
        print(f"[DEBUG] Query results count: {len(results) if results else 0}")
        
        if not results:
            print(f"[DEBUG] Results empty or None, returning no data message")
            return ChatResponse(
                response="Query berhasil dijalankan tetapi tidak ada data yang ditemukan.",
                query_type="table",
                sql_query=sql_query
            )
        
        # Determine response type and format data
        intent_type = intent.get("type", "table")
        chart_type = intent.get("chart_type")
        
        if intent_type == "chart":
            # Format for chart with preferred type
            chart_data = chart_generator.format_for_chart(
                results, 
                intent_type,
                preferred_type=chart_type
            )
            
            chart_type_name = chart_type or chart_data.get("type", "chart")
            response = f"Berikut adalah visualisasi data Anda dalam format {chart_type_name} ({len(results)} baris data)."
            
            return ChatResponse(
                response=response,
                chart_data=chart_data,
                query_type="chart",
                sql_query=sql_query
            )
        else:
            # Format for table
            table_data = chart_generator.format_for_table(results)
            response = f"Berikut adalah data yang Anda minta ({len(results)} baris)."
            
            return ChatResponse(
                response=response,
                table_data=table_data,
                query_type="table",
                sql_query=sql_query
            )
            
    except Exception as e:
        return ChatResponse(
            response=f"Terjadi kesalahan: {str(e)}",
            query_type="error"
        )
