"""
Utility helper functions
"""


def sanitize_sql(sql: str) -> str:
    """
    Basic SQL sanitization (not a replacement for parameterized queries)
    """
    # Remove dangerous keywords
    dangerous = ['drop', 'delete', 'insert', 'update', 'alter', 'create', 'truncate']
    sql_lower = sql.lower()
    
    for keyword in dangerous:
        if keyword in sql_lower:
            raise ValueError(f"SQL contains dangerous keyword: {keyword}")
    
    return sql


def format_error_message(error: Exception) -> str:
    """
    Format error message for user-friendly display
    """
    error_str = str(error)
    
    # Common database errors
    if "access denied" in error_str.lower():
        return "Akses ditolak. Periksa username dan password."
    elif "unknown database" in error_str.lower():
        return "Database tidak ditemukan."
    elif "can't connect" in error_str.lower():
        return "Tidak dapat terhubung ke database. Periksa host dan port."
    elif "syntax error" in error_str.lower():
        return "Query SQL tidak valid."
    
    return f"Terjadi kesalahan: {error_str}"
