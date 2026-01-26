import os
import re
from typing import Dict, List, Any, Optional
from difflib import get_close_matches

# LangChain imports
from langchain_community.llms import LlamaCpp
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain


class QueryAnalyzer:
    """
    Analyze natural language queries and generate SQL
    Uses rule-based approach with LangChain LLM support
    """
    
    def __init__(self):
        self.llm_enabled = os.getenv("LLM_ENABLED", "false").lower() == "true"
        self.llm_chain = None
        self.table_extraction_chain = None
        self.where_extraction_chain = None
        
        # Initialize LLM with LangChain if enabled
        if self.llm_enabled:
            try:
                model_path = os.getenv("LLM_MODEL_PATH", "./models/qwen2.5-3b-instruct-q4_k_m.gguf")
                if os.path.exists(model_path):
                    # Initialize LlamaCpp with LangChain
                    self.llm = LlamaCpp(
                        model_path=model_path,
                        n_ctx=int(os.getenv("LLM_CONTEXT_LENGTH", 4096)),
                        n_threads=int(os.getenv("LLM_THREADS", 8)),
                        n_batch=int(os.getenv("LLM_BATCH_SIZE", 512)),
                        temperature=float(os.getenv("LLM_TEMPERATURE", 0.2)),
                        max_tokens=int(os.getenv("LLM_MAX_TOKENS", 256)),
                        verbose=False
                    )
                    print("✓ LLM initialized with LangChain successfully")
                else:
                    print(f"✗ LLM model not found at {model_path}, using rule-based fallback")
                    self.llm_enabled = False
            except Exception as e:
                print(f"✗ Failed to initialize LLM: {e}, using rule-based fallback")
                self.llm_enabled = False
    
    def analyze_intent(self, message: str) -> Dict[str, Any]:
        """
        Analyze user intent from message
        Returns: dict with 'type' (chart/table/schema/list), 'chart_type' (pie/bar/line/etc), 'group_by' fields
        """
        message_lower = message.lower()
        
        # Check for SCHEMA/STRUCTURE intent first
        schema_keywords = ['struktur', 'schema']
        if any(keyword in message_lower for keyword in schema_keywords):
            return {
                "type": "schema",
                "chart_type": None,
                "group_by": []
            }
        
        # Check for LIST intent (list all tables)
        list_keywords = ['list', 'daftar', 'semua table', 'all table']
        if any(keyword in message_lower for keyword in list_keywords):
            return {
                "type": "list",
                "chart_type": None,
                "group_by": []
            }
        
        # Chart type keywords
        chart_type_map = {
            'pie': ['pie', 'pai'],
            'doughnut': ['doughnut', 'donat', 'donut'],
            'bar': ['bar', 'batang', 'kolom'],
            'line': ['line', 'garis', 'trend'],
            'radar': ['radar', 'spider'],
            'polarArea': ['polar', 'area']
        }
        
        # Detect specific chart type
        detected_chart_type = None
        for chart_type, keywords in chart_type_map.items():
            # Use word-boundary match to avoid false positives (e.g., "baru" should not trigger "bar")
            if any(re.search(rf"\b{re.escape(keyword)}\b", message_lower) for keyword in keywords):
                detected_chart_type = chart_type
                break
        
        # Chart intent keywords
        chart_keywords = [
            'chart', 'graph', 'plot', 'visualize', 'visualisasi',
            'grafik', 'diagram'
        ]
        
        # Table keywords
        table_keywords = [
            'show', 'display', 'tampilkan', 'lihat',
            'table', 'tabel', 'data'
        ]
        
        # Extract GROUP BY fields
        group_by_fields = self._extract_group_by_fields(message_lower)
        
        # Determine intent type
        intent_type = "table"  # default
        # Only switch to chart if user explicitly mentions chart-related keywords
        if any(keyword in message_lower for keyword in chart_keywords) or detected_chart_type:
            intent_type = "chart"
        
        return {
            "type": intent_type,
            "chart_type": detected_chart_type,
            "group_by": group_by_fields
        }
    
    def _extract_group_by_fields(self, message: str) -> List[str]:
        """
        Extract GROUP BY fields from natural language
        Examples: "group by category", "per category and status", "by month and year"
        "kelompokan berdasarkan role", "kelompokan berdasarkan role dan divisi"
        """
        group_fields = []
        
        # Pattern 1: "group by X" or "group by X and Y"
        match = re.search(r'group\s+by\s+([\w\s,]+)', message)
        if match:
            fields_str = match.group(1)
            # Split by 'and', 'dan', or comma
            fields = re.split(r'\s+(?:and|dan|,)\s+|,\s*', fields_str)
            group_fields.extend([f.strip() for f in fields if f.strip()])
        
        # Pattern 2: "per X" or "berdasarkan X" or "kelompokan berdasarkan X"
        patterns = [
            r'(?:per|berdasarkan)\s+([\w\s]+?)(?:\s+(?:and|dan)\s+([\w\s]+?))?(?:\s+lalu|\s+dan\s+buat|\s|$)',
            r'kelompokan\s+(?:berdasarkan|by)\s+([\w\s]+?)(?:\s+(?:and|dan)\s+([\w\s]+?))?(?:\s+lalu|\s+dan\s+buat|\s|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message)
            if match:
                for field_group in match.groups():
                    if field_group:
                        # Clean up and split by 'and', 'dan', or comma
                        fields = re.split(r'\s+(?:and|dan|,)\s+|,\s*', field_group)
                        group_fields.extend([f.strip() for f in fields if f.strip()])
        
        return list(set(group_fields))  # Remove duplicates
    
    def _extract_where_conditions(self, message: str, column_names: List[str], db_type: str = "mysql") -> Optional[str]:
        """
        Extract WHERE conditions from natural language
        Examples: "dimana role adalah admin", "where status = active", "yang rolenya admin"
        Uses regex patterns first, then LLM fallback if enabled
        Supports: mysql, postgresql, oracle, mssql
        """
        message_lower = message.lower()
        conditions = []
        
        # Try regex patterns first
        regex_conditions = self._extract_where_with_regex(message_lower, column_names, db_type)
        if regex_conditions:
            return regex_conditions
        
        # If no regex match and LLM is enabled, use LLM fallback
        if self.llm_enabled and hasattr(self, 'llm'):
            return self._extract_where_with_llm(message, column_names)
        
        return None
    
    def _extract_where_with_regex(self, message: str, column_names: List[str], db_type: str = "mysql") -> Optional[str]:
        """Extract WHERE conditions using regex patterns - supports multiple database types"""
        message_lower = message.lower()
        conditions = []
        
        # Database-specific date functions
        date_functions = {
            'mysql': {
                'today': 'DATE({col}) = CURDATE()',
                'yesterday': 'DATE({col}) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)',
                'this_month': 'MONTH({col}) = MONTH(CURDATE()) AND YEAR({col}) = YEAR(CURDATE())',
                'this_year': 'YEAR({col}) = YEAR(CURDATE())',
            },
            'oracle': {
                'today': 'TRUNC({col}) = TRUNC(SYSDATE)',
                'yesterday': 'TRUNC({col}) = TRUNC(SYSDATE - 1)',
                'this_month': 'TO_CHAR({col}, \'MM-YYYY\') = TO_CHAR(SYSDATE, \'MM-YYYY\')',
                'this_year': 'TO_CHAR({col}, \'YYYY\') = TO_CHAR(SYSDATE, \'YYYY\')',
            },
            'postgresql': {
                'today': 'DATE({col}) = CURRENT_DATE',
                'yesterday': 'DATE({col}) = CURRENT_DATE - INTERVAL \'1 day\'',
                'this_month': 'DATE_TRUNC(\'month\', {col}) = DATE_TRUNC(\'month\', CURRENT_DATE)',
                'this_year': 'DATE_TRUNC(\'year\', {col}) = DATE_TRUNC(\'year\', CURRENT_DATE)',
            },
            'mssql': {
                'today': 'CAST({col} AS DATE) = CAST(GETDATE() AS DATE)',
                'yesterday': 'CAST({col} AS DATE) = CAST(DATEADD(DAY, -1, GETDATE()) AS DATE)',
                'this_month': 'MONTH({col}) = MONTH(GETDATE()) AND YEAR({col}) = YEAR(GETDATE())',
                'this_year': 'YEAR({col}) = YEAR(GETDATE())',
            }
        }
        
        # Get appropriate date functions for this database
        db_type_lower = db_type.lower()
        date_funcs = date_functions.get(db_type_lower, date_functions['mysql'])  # Default to MySQL
        
        # Check for date-related keywords first
        date_keywords = {
            'hari ini|today|today\'s': 'today',
            'hari kemarin|yesterday|kemarin': 'yesterday',
            'bulan ini|this month': 'this_month',
            'tahun ini|this year|tahun sekarang': 'this_year',
        }
        
        date_found = False
        for keywords, date_key in date_keywords.items():
            for keyword in keywords.split('|'):
                if keyword in message_lower:
                    # Try to find actual datetime column in schema
                    # Include common Indonesian terms for date/time to avoid missing columns like "tgl_login" or "waktu_login"
                    datetime_cols = [
                        col for col in column_names
                        if any(dt in col.lower() for dt in ['time', 'date', 'created', 'login', 'tgl', 'tanggal', 'waktu'])
                    ]
                    if datetime_cols:
                        # Use first datetime column found
                        date_col = datetime_cols[0]
                        # Get the appropriate SQL for this database
                        date_sql = date_funcs[date_key].format(col=date_col)
                        conditions.append(date_sql)
                        date_found = True
                        break
            if date_found:
                break
        
        # FIRST: Handle exclusion of empty/null values (must be processed BEFORE general patterns)
        # This prevents "yang id_penggunanya kosong" from being treated as "id_pengguna = 'kosong'"
        empty_patterns = [
            r'hilangkan\s+yang\s+(\w+)(?:nya)?\s+(?:kosong|empty|null)',
            r'tanpa\s+(\w+)(?:nya)?\s+(?:kosong|empty|null)',
            r'(?:yang\s+)?(\w+)(?:nya)?\s+(?:kosong|empty|null)'
        ]

        for pattern in empty_patterns:
            matches = re.finditer(pattern, message_lower)
            for match in matches:
                col = match.group(1).strip()
                matched_col = self._fuzzy_match_column(col, column_names)
                if matched_col:
                    clause = f"{matched_col} IS NOT NULL AND {matched_col} <> ''"
                    if clause not in conditions:
                        conditions.append(clause)
        
        # SECOND: Pattern definitions for value matching (process AFTER empty/null patterns)
        # Handle partial-match filters like "kolom berisi X" / "kolom contains X" before exact-match patterns
        contains_patterns = [
            # "yang nationality berisi australia", "kolom contains australia", "kolom mengandung australia"
            (r'(?:yang\s+)?(\w+)(?:nya)?\s+(?:berisi|mengandung|contains|like)\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
        ]

        for pattern, num_groups in contains_patterns:
            matches = re.finditer(pattern, message_lower)
            for match in matches:
                column = match.group(1).strip()
                value = match.group(2).strip()

                # Skip empty/null keywords (handled earlier)
                if value.lower() in ['kosong', 'empty', 'null']:
                    continue

                matched_col = self._fuzzy_match_column(column, column_names)
                if matched_col:
                    value = re.sub(r'^(is|the)\s+', '', value).strip()
                    clause = f"UPPER({matched_col}) LIKE UPPER('%{value}%')"
                    if clause not in conditions:
                        conditions.append(clause)

        # Pattern definitions for exact value matching (processed after empty/null and contains patterns)
        patterns = [
            # "dimana X adalah Y" or "dimana Xnya adalah Y"
            (r'dimana\s+(\w+)(?:nya)?\s+(?:adalah|=|equal to)\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
            # "where X is Y"
            (r'where\s+(\w+)\s+(?:is|=|equal to|equals)\s+([\w\s]+?)(?:\s+(?:and|or|list|show)|$)', 2),
            # "untuk X Y" or "untuk Xnya Y"
            (r'untuk\s+(\w+)(?:nya)?\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
            # "yang Xnya menjadi Y"
            (r'yang\s+(\w+)(?:nya)?\s+menjadi\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
            # "yang Xnya adalah Y" or "yang Xnya Y" - but SKIP if value is kosong/empty/null
            (r'yang\s+(\w+)(?:nya)?\s+(?:adalah)?\s*([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
            # "dengan X Y"
            (r'dengan\s+(\w+)\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 2),
            # "yang menjadi X" - need to infer column from value
            (r'yang\s+menjadi\s+([\w\s]+?)(?:\s+(?:dan|or|lalu|buat|list|lihat|show|tampil)|$)', 1),
        ]
        
        for pattern, num_groups in patterns:
            matches = re.finditer(pattern, message_lower)
            for match in matches:
                if num_groups == 1:
                    # Pattern like "yang menjadi admin" - need to infer column
                    value = match.group(1).strip()
                    value = re.sub(r'^(is|the)\s+', '', value)
                    value = value.strip()
                    
                    # Strategy 1: Try to infer column by checking previous words in message
                    words_before = message_lower[:match.start()].split()
                    potential_col = None
                    
                    # Check last few words before pattern for column hints
                    for i in range(len(words_before)-1, max(len(words_before)-5, -1), -1):
                        word = words_before[i]
                        # Clean and try fuzzy match
                        word_clean = re.sub(r'[^a-z0-9_]', '', word)
                        if len(word_clean) >= 2:
                            matched = self._fuzzy_match_column(word_clean, column_names)
                            if matched:
                                potential_col = matched
                                break
                    
                    # Strategy 2: If no column found, infer from value keywords
                    if not potential_col:
                        # Look for column names that commonly relate to the value
                        value_keywords = value.lower().split()
                        for keyword in value_keywords:
                            # Try fuzzy match the value keyword with column names
                            matched = self._fuzzy_match_column(keyword, column_names)
                            if matched:
                                potential_col = matched
                                break
                    
                    # Strategy 3: Use first non-technical column (exclude id, timestamps, etc)
                    if not potential_col:
                        exclude_keywords = ['id', 'uuid', 'created', 'updated', 'modified', 'deleted', 'timestamp', 'date_']
                        for col in column_names:
                            col_lower = col.lower()
                            if not any(keyword in col_lower for keyword in exclude_keywords):
                                potential_col = col
                                break
                    
                    # Final fallback: use first column
                    if not potential_col and column_names:
                        potential_col = column_names[0]
                    
                    if potential_col:
                        conditions.append(f"UPPER({potential_col}) = UPPER('{value}')")
                        
                elif num_groups == 2:
                    # Pattern with explicit column and value
                    column = match.group(1).strip()
                    value = match.group(2).strip()
                    
                    # Skip if value is kosong/empty/null (already handled above)
                    if value.lower() in ['kosong', 'empty', 'null']:
                        continue
                    
                    # Fuzzy match column name
                    matched_col = self._fuzzy_match_column(column, column_names)
                    if matched_col:
                        # Clean value - only remove very specific words at start
                        value = re.sub(r'^(is|the)\s+', '', value)
                        value = value.strip()
                        # Convert to uppercase for case-insensitive comparison
                        conditions.append(f"UPPER({matched_col}) = UPPER('{value}')")
        
        if conditions:
            return " AND ".join(conditions)
        
        return None
    
    def _extract_where_with_llm(self, message: str, column_names: List[str]) -> Optional[str]:
        """
        Extract WHERE conditions using LLM with LangChain
        This reduces the need to constantly add new regex patterns
        """
        try:
            columns_str = ", ".join(column_names)
            
            prompt_template = PromptTemplate(
                input_variables=["columns", "query"],
                template="""You are a SQL WHERE clause extractor. Extract filter conditions from natural language queries.

Available columns: {columns}

User query: "{query}"

Instructions:
1. Identify which column is being filtered
2. Extract the filter value
3. Return ONLY the WHERE clause condition (without the word WHERE)
4. Use UPPER() function for case-insensitive comparison
5. If no filter detected, return "NONE"
6. Format: UPPER(column_name) = UPPER('value')

Examples:
Query: "tampilkan data untuk role admin"
Output: UPPER(role) = UPPER('admin')

Query: "lihat pengguna yang statusnya active"
Output: UPPER(status) = UPPER('active')

Query: "semua data"
Output: NONE

WHERE clause:"""
            )
            
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            result = chain.run(columns=columns_str, query=message).strip()
            
            # Check if LLM found a condition
            if result and result.upper() != "NONE":
                # Clean up the result
                result = result.replace("WHERE", "").strip()
                # Validate that column exists (fuzzy match)
                col_match = re.search(r'UPPER\((\w+)\)', result)
                if col_match:
                    extracted_col = col_match.group(1)
                    matched_col = self._fuzzy_match_column(extracted_col, column_names)
                    if matched_col:
                        # Replace with matched column name
                        result = result.replace(extracted_col, matched_col)
                        print(f"[LLM/LangChain] Extracted WHERE: {result}")
                        return result
            
            return None
            
        except Exception as e:
            print(f"[LLM/LangChain] WHERE extraction failed: {e}")
            return None

    
    def generate_sql(
        self,
        message: str,
        intent: str,
        schema_info: Dict[str, List[Dict[str, str]]],
        db_type: str = "mysql"
    ) -> Optional[str]:
        """
        Generate SQL query from natural language
        Handles different intent types: chart, table, schema (structure), list (tables)
        """
        # Handle SCHEMA intent (show table structure)
        if isinstance(intent, dict) and intent.get("type") == "schema":
            return self._generate_schema_query(message, schema_info)
        
        # Handle LIST intent (list all tables)
        if isinstance(intent, dict) and intent.get("type") == "list":
            return "LIST_TABLES"  # Special marker for backend to return table list
        
        # Handle regular SQL generation
        if self.llm_enabled and hasattr(self, 'llm'):
            return self._generate_sql_with_llm(message, schema_info)
        else:
            return self._generate_sql_rule_based(message, intent, schema_info, db_type)
    
    def _generate_schema_query(self, message: str, schema_info: Dict) -> Optional[str]:
        """
        Generate response for schema/structure queries
        Returns a marker that backend will handle to show table structure
        """
        message_lower = message.lower()
        
        # Extract table name
        table_name = None
        for table in schema_info.keys():
            if table.lower() in message_lower:
                table_name = table
                break
        
        if not table_name:
            # Try fuzzy match
            table_names = list(schema_info.keys())
            words = message.split()
            for word in words:
                matches = get_close_matches(word.lower(), [t.lower() for t in table_names], n=1, cutoff=0.6)
                if matches:
                    for table in table_names:
                        if table.lower() == matches[0]:
                            table_name = table
                            break
        
        if table_name:
            return f"SCHEMA_TABLE:{table_name}"
        
        return None
    
    
    def _generate_sql_with_llm(
        self,
        message: str,
        schema_info: Dict[str, List[Dict[str, str]]]
    ) -> Optional[str]:
        """Generate SQL using LLM with LangChain"""
        try:
            schema_text = self._format_schema_for_prompt(schema_info)
            table_names = ", ".join(schema_info.keys())
            
            prompt_template = PromptTemplate(
                input_variables=["tables", "schema", "query"],
                template="""You are a SQL query generator. Your task is to convert natural language to SQL.

IMPORTANT RULES:
1. The user may misspell table names or use partial names - find the closest matching table
2. Be flexible with typos (e.g., "dr_divisi", "divisi", "DR_DIVISI" all refer to "DR_DIVISI")
3. Generate ONLY the SQL query, no explanations
4. Use exact table and column names from the schema

Available Tables:
{tables}

Detailed Schema:
{schema}

User Input: "{query}"

Generate the SQL query to answer this request. Match table names flexibly (case-insensitive, handle typos).

SQL:"""
            )
            
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            sql = chain.run(
                tables=table_names,
                schema=schema_text,
                query=message
            ).strip()
            
            cleaned_sql = self._clean_sql(sql)
            print(f"[LLM/LangChain] Generated SQL: {cleaned_sql}")
            
            # Validate SQL starts with SELECT/INSERT/UPDATE/DELETE
            if not cleaned_sql or not any(cleaned_sql.upper().startswith(kw) for kw in ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'WITH']):
                print(f"[LLM/LangChain] Invalid SQL format: {cleaned_sql}")
                return None
            
            # Verify table exists in schema (case-insensitive)
            if not self._validate_sql_tables(cleaned_sql, schema_info):
                print(f"[LLM/LangChain] SQL references non-existent table")
                return None
                
            return cleaned_sql
            
        except Exception as e:
            print(f"[LLM/LangChain] Generation failed: {e}, falling back to rule-based")
            return None
    
    def _generate_sql_rule_based(
        self,
        message: str,
        intent: Dict[str, Any],
        schema_info: Dict[str, List[Dict[str, str]]],
        db_type: str = "mysql"
    ) -> Optional[str]:
        """Generate SQL using rule-based approach with LLM-assisted table extraction"""
        message_lower = message.lower()
        
        # Reset attempted table/field tracking
        self.last_attempted_table = None
        self.last_attempted_field = None
        
        # Check for JOIN queries first
        multiple_tables = self._extract_multiple_tables(message, schema_info)
        if multiple_tables and len(multiple_tables) >= 2:
            print(f"[JOIN] Multiple tables detected: {multiple_tables}")
            return self._generate_join_sql(message, intent, multiple_tables, schema_info, db_type)
        
        # Try LLM for table extraction first if enabled
        table_name = None
        if self.llm_enabled and hasattr(self, 'llm'):
            table_name = self._extract_table_name_with_llm(message, schema_info)
            if table_name:
                print(f"[LLM/LangChain] Extracted table: {table_name}")
        
        # Fallback to fuzzy matching only if LLM fails or disabled
        if not table_name:
            table_name = self._extract_table_name_fuzzy(message_lower, schema_info)
            if table_name:
                print(f"[Fuzzy] Extracted table: {table_name}")
        
        if not table_name:
            print(f"[Error] Could not extract table name from: {message}")
            return None
        
        # Get columns for the table
        columns = schema_info.get(table_name, [])
        column_names = [col["name"] for col in columns]

        # Detect ordering keyword (e.g., "terbaru", "latest")
        order_keywords = ['terbaru', 'terkini', 'latest', 'newest', 'recent', 'descending', 'desc', 'paling baru', 'last']
        order_requested = any(k in message_lower for k in order_keywords)
        order_by_col = None
        if order_requested:
            order_by_col = self._find_datetime_or_id_column(columns)
        
        # Extract WHERE conditions (pass original message, not message_lower)
        where_clause = self._extract_where_conditions(message, column_names, db_type)
        where_sql = f" WHERE {where_clause}" if where_clause else ""
        
        # Get GROUP BY fields from intent (supports multiple fields)
        group_by_fields = intent.get("group_by", [])
        matched_group_cols = []
        unmatched_fields = []
        
        if group_by_fields:
            # Match each field with fuzzy matching
            for field in group_by_fields:
                matched_col = self._fuzzy_match_column(field, column_names)
                if matched_col:
                    matched_group_cols.append(matched_col)
                else:
                    unmatched_fields.append(field)
        
        # Store unmatched fields for error reporting
        if unmatched_fields:
            self.last_attempted_field = ", ".join(unmatched_fields)
        
        # If GROUP BY detected but no explicit aggregate keyword, default to COUNT
        if matched_group_cols and not any(word in message_lower for word in ['count', 'sum', 'average', 'avg', 'max', 'min', 'jumlah', 'total', 'rata-rata']):
            group_by_clause = ", ".join(matched_group_cols)
            select_cols = ", ".join(matched_group_cols)
            return f"SELECT {select_cols}, COUNT(*) as count FROM {table_name}{where_sql} GROUP BY {group_by_clause}"
        
        # Check for aggregate functions
        if any(word in message_lower for word in ['count', 'jumlah', 'berapa', 'hitung']):
            # COUNT query
            if matched_group_cols:
                group_by_clause = ", ".join(matched_group_cols)
                select_cols = ", ".join(matched_group_cols)
                return f"SELECT {select_cols}, COUNT(*) as count FROM {table_name}{where_sql} GROUP BY {group_by_clause}"
            elif 'group by' in message_lower or 'per' in message_lower:
                # Try to find grouping column
                group_col = self._find_grouping_column_fuzzy(message_lower, column_names)
                if group_col:
                    return f"SELECT {group_col}, COUNT(*) as count FROM {table_name}{where_sql} GROUP BY {group_col}"
            else:
                # Check if asking for count of specific entity (berapa user, berapa karyawan, etc)
                # Extract entity noun (user, karyawan, etc.)
                entity_keywords = ['user', 'karyawan', 'employee', 'customer', 'pelanggan', 'transaksi', 'transaction', 'order', 'pesanan']
                for keyword in entity_keywords:
                    if keyword in message_lower:
                        # Try to find column matching this entity
                        potential_cols = [col for col in column_names if keyword in col.lower()]
                        if potential_cols:
                            # Found a matching column (e.g., user_id for keyword 'user')
                            # Use DISTINCT for counting unique entities
                            col_to_count = potential_cols[0]
                            return f"SELECT COUNT(DISTINCT {col_to_count}) as total FROM {table_name}{where_sql}"
                
            # Default COUNT query
            return f"SELECT COUNT(*) as total FROM {table_name}{where_sql}"
        
        if any(word in message_lower for word in ['sum', 'total', 'jumlah total', 'penjumlahan']):
            numeric_col = self._find_numeric_column_fuzzy(message_lower, columns)
            if numeric_col:
                if matched_group_cols:
                    group_by_clause = ", ".join(matched_group_cols)
                    select_cols = ", ".join(matched_group_cols)
                    return f"SELECT {select_cols}, SUM({numeric_col}) as total FROM {table_name}{where_sql} GROUP BY {group_by_clause}"
                elif 'group by' in message_lower or 'per' in message_lower:
                    group_col = self._find_grouping_column_fuzzy(message_lower, column_names)
                    if group_col:
                        return f"SELECT {group_col}, SUM({numeric_col}) as total FROM {table_name}{where_sql} GROUP BY {group_col}"
                return f"SELECT SUM({numeric_col}) as total FROM {table_name}{where_sql}"
        
        if any(word in message_lower for word in ['average', 'rata-rata', 'avg', 'rerata']):
            numeric_col = self._find_numeric_column_fuzzy(message_lower, columns)
            if numeric_col:
                if matched_group_cols:
                    group_by_clause = ", ".join(matched_group_cols)
                    select_cols = ", ".join(matched_group_cols)
                    return f"SELECT {select_cols}, AVG({numeric_col}) as average FROM {table_name}{where_sql} GROUP BY {group_by_clause}"
                elif 'group by' in message_lower or 'per' in message_lower:
                    group_col = self._find_grouping_column_fuzzy(message_lower, column_names)
                    if group_col:
                        return f"SELECT {group_col}, AVG({numeric_col}) as average FROM {table_name}{where_sql} GROUP BY {group_col}"
                return f"SELECT AVG({numeric_col}) as average FROM {table_name}{where_sql}"
        
        # Default: SELECT all with LIMIT/ROWNUM depending on DB type
        limit = self._extract_limit(message_lower)
        base_sql = f"SELECT * FROM {table_name}{where_sql}"
        if order_by_col:
            base_sql = f"{base_sql} ORDER BY {order_by_col} DESC"
        return self._apply_limit(base_sql, limit, db_type)

    def _find_datetime_or_id_column(self, columns: List[Dict[str, str]]) -> Optional[str]:
        """Pick the best column for ordering by recency; fall back to an id column."""
        # Prefer datetime-like columns
        datetime_hints = ['time', 'date', 'created', 'updated', 'modified', 'timestamp', 'login', 'tgl', 'tanggal', 'waktu']
        for col in columns:
            name_lower = col["name"].lower()
            if any(hint in name_lower for hint in datetime_hints):
                return col["name"]
        # Fallback to id columns
        for col in columns:
            name_lower = col["name"].lower()
            if name_lower == 'id' or name_lower.endswith('_id'):
                return col["name"]
        return None
    
    def _fuzzy_match_column(self, field: str, column_names: List[str]) -> Optional[str]:
        """
        Fuzzy match field name to column names (handles typos)
        Example: 'sles' -> 'sales', 'ctegory' -> 'category'
        """
        field_lower = field.lower().strip()
        
        # Exact match first
        for col in column_names:
            if col.lower() == field_lower:
                return col
        
        # Fuzzy match using difflib (finds close matches)
        matches = get_close_matches(field_lower, [c.lower() for c in column_names], n=1, cutoff=0.6)
        if matches:
            # Return original case column name
            for col in column_names:
                if col.lower() == matches[0]:
                    return col
        
        return None
    
    def _extract_table_name_fuzzy(self, message: str, schema_info: Dict) -> Optional[str]:
        """Extract table name from message with fuzzy matching"""
        message_lower = message.lower()
        
        print(f"[DEBUG] Extracting table from message: '{message}' (lowercase: '{message_lower}')")
        print(f"[DEBUG] Available tables: {list(schema_info.keys())[:5]}...")  # Show first 5 tables
        
        # Try exact match first (case-insensitive)
        for table in schema_info.keys():
            if table.lower() in message_lower:
                print(f"[DEBUG] Found exact match: {table}")
                return table
        
        print(f"[DEBUG] No exact match, trying fuzzy matching...")
        
        # Try fuzzy match
        table_names = list(schema_info.keys())
        words = message.split()
        attempted_table = None
        for word in words:
            word_lower = word.lower()
            # Skip common words
            if word_lower in ['table', 'tabel', 'dari', 'from', 'data', 'tampilkan', 'show', 'detail', 'lihat']:
                continue
            # Store potential table name for error message
            if len(word) > 2 and not attempted_table:
                attempted_table = word
            # Lower cutoff to 0.6 for better fuzzy matching (e.g., "produk" -> "products")
            matches = get_close_matches(word_lower, [t.lower() for t in table_names], n=1, cutoff=0.6)
            if matches:
                print(f"[DEBUG] Fuzzy matched '{word}' to '{matches[0]}'")
                for table in table_names:
                    if table.lower() == matches[0]:
                        return table
        
        # Store attempted table name for error reporting
        if attempted_table and not hasattr(self, 'last_attempted_table'):
            self.last_attempted_table = attempted_table
        
        return None
    
    def _generate_join_sql(
        self,
        message: str,
        intent: Dict[str, Any],
        tables: List[str],
        schema_info: Dict[str, List[Dict[str, str]]],
        db_type: str = "mysql"
    ) -> Optional[str]:
        """Generate JOIN SQL for multi-table queries"""
        message_lower = message.lower()
        
        if len(tables) < 2:
            return None
        
        table1 = tables[0]
        table2 = tables[1]
        
        print(f"[JOIN] Generating JOIN SQL for {table1} and {table2}")
        
        # Extract JOIN condition
        join_condition = self._extract_join_condition(message, table1, table2, schema_info)
        if not join_condition:
            print(f"[JOIN] Could not determine join condition")
            return None
        
        # Determine JOIN type
        join_type = self._determine_join_type(message)
        
        # Get all columns for both tables
        columns1 = schema_info.get(table1, [])
        columns2 = schema_info.get(table2, [])
        all_columns = [col["name"] for col in columns1] + [col["name"] for col in columns2]
        
        # Extract WHERE conditions
        where_clause = self._extract_where_conditions(message, all_columns, db_type)
        where_sql = f" WHERE {where_clause}" if where_clause else ""
        
        # Detect ordering
        order_keywords = ['terbaru', 'terkini', 'latest', 'newest', 'recent', 'descending', 'desc', 'paling baru', 'last']
        order_requested = any(k in message_lower for k in order_keywords)
        order_by_col = None
        if order_requested:
            # Try to find datetime column in either table
            for col in columns1 + columns2:
                name_lower = col["name"].lower()
                if any(hint in name_lower for hint in ['time', 'date', 'created', 'updated', 'tgl', 'tanggal', 'waktu', 'login']):
                    order_by_col = f"{table1}.{col['name']}"
                    break
        
        order_sql = f" ORDER BY {order_by_col} DESC" if order_by_col else ""
        
        # Check for aggregate functions
        if any(word in message_lower for word in ['count', 'jumlah', 'berapa', 'hitung']):
            # Default JOIN with COUNT
            group_by_fields = intent.get("group_by", [])
            if group_by_fields:
                matched_cols = []
                for field in group_by_fields:
                    matched = self._fuzzy_match_column(field, all_columns)
                    if matched:
                        matched_cols.append(matched)
                
                if matched_cols:
                    group_clause = ", ".join(matched_cols)
                    select_clause = ", ".join(matched_cols) + ", COUNT(*) as count"
                    return f"SELECT {select_clause} FROM {table1} {join_type} JOIN {table2} ON {join_condition}{where_sql} GROUP BY {group_clause}{order_sql}"
            
            # Default COUNT
            return f"SELECT COUNT(*) as total FROM {table1} {join_type} JOIN {table2} ON {join_condition}{where_sql}"
        
        # Default: SELECT all - but limit to important columns to avoid too many columns
        # Prefer columns with meaningful names (exclude ID, CREATED_AT, UPDATED_AT if both tables have them)
        limit = self._extract_limit(message_lower)
        
        # Select key columns from both tables
        cols_t1 = [col['name'] for col in columns1]
        cols_t2 = [col['name'] for col in columns2]
        
        # Get key columns (exclude technical columns)
        exclude_keywords = ['id', 'created_at', 'updated_at', 'deleted_at', 'uuid']
        key_cols_t1 = [c for c in cols_t1 if not any(ex in c.lower() for ex in exclude_keywords)]
        key_cols_t2 = [c for c in cols_t2 if not any(ex in c.lower() for ex in exclude_keywords)]
        
        # If filtering out too many, keep some important ones
        if len(key_cols_t1) < 2:
            key_cols_t1 = cols_t1[:5]
        if len(key_cols_t2) < 2:
            key_cols_t2 = cols_t2[:5]
        
        select_cols_t1 = ", ".join([f"{table1}.{c}" for c in key_cols_t1[:10]])  # Limit to 10 cols per table
        select_cols_t2 = ", ".join([f"{table2}.{c}" for c in key_cols_t2[:10]])
        
        sql = f"SELECT {select_cols_t1}, {select_cols_t2} FROM {table1} {join_type} JOIN {table2} ON {join_condition}{where_sql}{order_sql}"
        return self._apply_limit(sql, limit, db_type)
    
    def _extract_multiple_tables(self, message: str, schema_info: Dict) -> Optional[List[str]]:
        """
        Extract multiple table names for JOIN queries
        Examples: "gabung dc_log dan dr_pengguna", "gabungkan dc_log dan dr_pengguna", "data dari dc_log dan dr_divisi"
        Returns list of table names if multiple tables found, None otherwise
        """
        message_lower = message.lower()
        
        # Check if this is a JOIN query
        join_keywords = ['gabung', 'gabungkan', 'join', 'gabungan', 'dan', 'dengan', 'bersama']
        is_join_query = any(keyword in message_lower for keyword in join_keywords)
        
        if not is_join_query:
            return None
        
        # Extract table names
        table_names = list(schema_info.keys())
        found_tables = []
        
        for table in table_names:
            if table.lower() in message_lower:
                found_tables.append(table)
        
        # Also try fuzzy matching for each word
        words = message.split()
        for word in words:
            word_lower = word.lower()
            if word_lower in ['dan', 'dan', 'dengan', 'bersama', 'join', 'gabung']:
                continue
            
            matches = get_close_matches(word_lower, [t.lower() for t in table_names], n=1, cutoff=0.6)
            if matches:
                for table in table_names:
                    if table.lower() == matches[0] and table not in found_tables:
                        found_tables.append(table)
        
        # Return only if multiple tables found
        return found_tables if len(found_tables) > 1 else None
    
    def _extract_join_condition(self, message: str, table1: str, table2: str, schema_info: Dict) -> Optional[str]:
        """
        Extract JOIN condition from message
        Examples: 
        - "berdasarkan id_pengguna"
        - "on id_pengguna"
        - "melalui id"
        - "field id_pengguna dan field id" (field1 dari table1, field2 dari table2)
        - "dc_log field id_pengguna dan du_pengguna field id" (explicit table.field)
        Returns: "table1.col ON table2.col" or None
        """
        message_lower = message.lower()
        columns_t1 = [col['name'] for col in schema_info.get(table1, [])]
        columns_t2 = [col['name'] for col in schema_info.get(table2, [])]
        
        # Pattern 1: Explicit format "table1 field XXX dan table2 field YYY" (case-insensitive)
        pattern_explicit = rf'{re.escape(table1.lower())}\s+field\s+(\w+)\s+dan\s+{re.escape(table2.lower())}\s+field\s+(\w+)'
        match = re.search(pattern_explicit, message_lower)
        if match:
            field1 = match.group(1).strip()
            field2 = match.group(2).strip()
            matched_col1 = self._fuzzy_match_column(field1, columns_t1)
            matched_col2 = self._fuzzy_match_column(field2, columns_t2)
            if matched_col1 and matched_col2:
                return f"{table1}.{matched_col1} = {table2}.{matched_col2}"
        
        # Pattern 2: "field XXX dan field YYY"
        pattern_generic = r'field\s+(\w+)\s+dan\s+field\s+(\w+)'
        match = re.search(pattern_generic, message_lower)
        if match:
            field1 = match.group(1).strip()
            field2 = match.group(2).strip()
            print(f"[DEBUG JOIN] Pattern 2 matched: field1='{field1}', field2='{field2}'")
            matched_col1 = self._fuzzy_match_column(field1, columns_t1)
            matched_col2 = self._fuzzy_match_column(field2, columns_t2)
            print(f"[DEBUG JOIN] Matched columns: {table1}.{matched_col1} = {table2}.{matched_col2}")
            if matched_col1 and matched_col2:
                return f"{table1}.{matched_col1} = {table2}.{matched_col2}"
        
        # Pattern 3: "berdasarkan", "on", "melalui" patterns
        patterns = [
            r'berdasarkan\s+(\w+)',
            r'on\s+(\w+)',
            r'melalui\s+(\w+)',
            r'join\s+on\s+(\w+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message_lower)
            if match:
                field = match.group(1).strip()
                # Try to match field in both tables
                matched_col1 = self._fuzzy_match_column(field, columns_t1)
                matched_col2 = self._fuzzy_match_column(field, columns_t2)
                
                if matched_col1 and matched_col2:
                    return f"{table1}.{matched_col1} = {table2}.{matched_col2}"
                elif matched_col1:
                    return f"{table1}.{matched_col1} = {table2}.{matched_col1}"
                elif matched_col2:
                    return f"{table1}.{matched_col2} = {table2}.{matched_col2}"
        
        # Pattern 4: Try to find common ID columns (common pattern: id_XXX or XXX_id)
        for col1 in columns_t1:
            for col2 in columns_t2:
                col1_lower = col1.lower()
                col2_lower = col2.lower()
                # Check if column names match (e.g., id_pengguna in both tables)
                if col1_lower == col2_lower and 'id' in col1_lower:
                    return f"{table1}.{col1} = {table2}.{col2}"
        
        return None
    
    def _determine_join_type(self, message: str) -> str:
        """
        Determine JOIN type from message
        Returns: 'INNER', 'LEFT', 'RIGHT', 'FULL' (default: INNER)
        """
        message_lower = message.lower()
        
        if 'left' in message_lower or 'kiri' in message_lower:
            return 'LEFT'
        elif 'right' in message_lower or 'kanan' in message_lower:
            return 'RIGHT'
        elif 'full' in message_lower or 'penuh' in message_lower or 'outer' in message_lower:
            return 'FULL'
        else:
            return 'INNER'  # Default
    
    def _find_grouping_column_fuzzy(self, message: str, column_names: List[str]) -> Optional[str]:
        """Find column to group by with fuzzy matching"""
        # Extract potential column names from message
        words = message.split()
        
        for word in words:
            # Clean word
            word_clean = re.sub(r'[^a-z0-9_]', '', word)
            if len(word_clean) < 2:
                continue
            
            # Try fuzzy match
            matched_col = self._fuzzy_match_column(word_clean, column_names)
            if matched_col and 'id' not in matched_col.lower():
                return matched_col
        
        # Return first non-id column as fallback
        for col in column_names:
            if 'id' not in col.lower():
                return col
        
        return None
    
    def _find_numeric_column_fuzzy(self, message: str, columns: List[Dict]) -> Optional[str]:
        """Find numeric column from message with fuzzy matching"""
        numeric_types = ['int', 'integer', 'decimal', 'numeric', 'float', 'double', 'real']
        column_names = [col["name"] for col in columns]
        
        # Extract words from message
        words = message.split()
        
        # Try fuzzy match for each word
        for word in words:
            word_clean = re.sub(r'[^a-z0-9_]', '', word.lower())
            if len(word_clean) < 2:
                continue
            
            matched_col = self._fuzzy_match_column(word_clean, column_names)
            if matched_col:
                # Check if it's numeric
                for col in columns:
                    if col["name"] == matched_col and any(t in col["type"].lower() for t in numeric_types):
                        return col["name"]
        
        # Return first numeric column as fallback
        for col in columns:
            if any(t in col["type"].lower() for t in numeric_types):
                return col["name"]
        
        return None
    
    def _find_numeric_column(self, message: str, columns: List[Dict]) -> Optional[str]:
        """Find numeric column from message or schema"""
        numeric_types = ['int', 'integer', 'decimal', 'numeric', 'float', 'double', 'real']
        
        # Try to find mentioned column
        for col in columns:
            if col["name"].lower() in message:
                if any(t in col["type"].lower() for t in numeric_types):
                    return col["name"]
        
        # Return first numeric column
        for col in columns:
            if any(t in col["type"].lower() for t in numeric_types):
                return col["name"]
        
        return None
    
    def _extract_limit(self, message: str) -> int:
        """Extract LIMIT value from message"""
        # Look for numbers
        numbers = re.findall(r'\d+', message)
        if numbers:
            return min(int(numbers[0]), 1000)  # Max 1000
        return 100  # Default
    
    def _apply_limit(self, sql: str, limit: int, db_type: str) -> str:
        """Apply LIMIT clause based on database type"""
        db_type_lower = db_type.lower()
        
        if db_type_lower == "oracle":
            # Oracle uses FETCH FIRST n ROWS ONLY (Oracle 12c+) or ROWNUM
            return f"{sql} FETCH FIRST {limit} ROWS ONLY"
        elif db_type_lower in ["mysql", "postgresql"]:
            # MySQL and PostgreSQL use LIMIT
            return f"{sql} LIMIT {limit}"
        else:
            # Default to LIMIT
            return f"{sql} LIMIT {limit}"
    
    def _format_schema_for_prompt(self, schema_info: Dict) -> str:
        """Format schema information for LLM prompt"""
        schema_text = ""
        for table, columns in schema_info.items():
            cols = ", ".join([f"{col['name']} ({col['type']})" for col in columns])
            schema_text += f"Table: {table}\nColumns: {cols}\n\n"
        return schema_text
    
    def _clean_sql(self, sql: str) -> str:
        """Clean and validate SQL query"""
        # Remove markdown code blocks
        sql = re.sub(r'```sql\s*|\s*```', '', sql)
        
        # Extract only the SQL query part (stop at common LLM artifacts)
        # Stop at newlines followed by explanatory text
        stop_patterns = [
            r'\n\n',  # Double newline usually indicates end of SQL
            r'\nHuman:',
            r'\nAssistant:',
            r'\nExplanation:',
            r'\nNote:',
            r'\n\d+\.',  # Numbered lists
            r'\nThe query',
            r'\nThis query',
        ]
        
        for pattern in stop_patterns:
            match = re.search(pattern, sql, re.IGNORECASE)
            if match:
                sql = sql[:match.start()]
                break
        
        # Remove extra whitespace
        sql = ' '.join(sql.split())
        # Remove trailing semicolon if present
        sql = sql.rstrip(';')
        return sql.strip()
    
    def _extract_table_name_with_llm(self, message: str, schema_info: Dict) -> Optional[str]:
        """Extract table name using LLM with LangChain - handles typos and variations"""
        try:
            table_names = list(schema_info.keys())
            table_list = "\n".join([f"- {table}" for table in table_names])
            
            prompt_template = PromptTemplate(
                input_variables=["tables", "query"],
                template="""You are a table name extractor. Given a user query and available tables, identify which table the user is referring to.

Available Tables:
{tables}

User Query: "{query}"

IMPORTANT:
- The user may misspell the table name (e.g., "dr_divisi", "divisi", "DR_DIVISI")
- Match case-insensitively
- Handle partial names (e.g., "divisi" should match "DR_DIVISI")
- Return ONLY the exact table name from the list above
- If no match found, return "NONE"

Table Name:"""
            )
            
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            result = chain.run(tables=table_list, query=message).strip()
            
            print(f"[LLM/LangChain] Table extraction result: '{result}'")
            
            # Validate result is in table_names (case-insensitive)
            if result and result != "NONE":
                for table in table_names:
                    if table.upper() == result.upper():
                        return table
            
            return None
            
        except Exception as e:
            print(f"[LLM/LangChain] Table extraction failed: {e}")
            return None
    
    def _validate_sql_tables(self, sql: str, schema_info: Dict) -> bool:
        """Validate that SQL only references tables that exist in schema"""
        sql_upper = sql.upper()
        table_names = [table.upper() for table in schema_info.keys()]
        
        # Extract table names from SQL (simple FROM clause extraction)
        from_match = re.search(r'FROM\s+(\w+)', sql_upper)
        if from_match:
            referenced_table = from_match.group(1)
            return referenced_table in table_names
        
        return True  # If we can't extract, assume valid
