# Backend - Database to Chart API

FastAPI backend untuk aplikasi Database to Chart dengan AI-powered chat interface.

## 🚀 Quick Start

```bash
cd backend
docker-compose up --build
```

Backend akan berjalan di: **http://localhost:8000**

## 📚 API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Health Check
- `GET /` - Basic health check
- `GET /health` - Detailed health check with LLM status

### Database Operations
- `POST /api/database/test-connection` - Test database connection
- `POST /api/database/get-tables` - Get list of tables
- `POST /api/database/get-schema` - Get table schema

### Chat Interface
- `POST /api/chat/message` - Process natural language query

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   ├── routers/
│   │   ├── database.py      # Database endpoints
│   │   └── chat.py          # Chat endpoints
│   ├── services/
│   │   ├── db_connector.py      # Database connection handler
│   │   ├── query_analyzer.py    # Query analysis & SQL generation
│   │   └── chart_generator.py   # Data formatting for charts
│   └── utils/
│       └── helpers.py       # Utility functions
├── models/                  # LLM models directory (optional)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## 🔧 Configuration

Edit `.env` file:

```env
BACKEND_PORT=8000
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# LLM (Optional - set to false to use rule-based approach)
LLM_ENABLED=false
LLM_MODEL_PATH=./models/seallm-7b-v2.5-q5_k_m.gguf

# Database
DB_CONNECTION_TIMEOUT=30
DB_QUERY_TIMEOUT=60

# Development
DEBUG=true
LOG_LEVEL=INFO
```

## 🤖 LLM Support (Optional)

Backend mendukung offline LLM untuk query generation yang lebih advanced. Defaultnya menggunakan rule-based approach.

Untuk mengaktifkan LLM:

1. Download model (lihat `models/README.md`)
2. Set `LLM_ENABLED=true` di `.env`
3. Restart container

## 🔥 Hot Reload

Hot reload aktif di development mode. Setiap perubahan file `.py` akan otomatis restart uvicorn.

## 🗃️ Supported Databases

- MySQL
- PostgreSQL

## 📝 Example API Requests

### Test Connection

```bash
curl -X POST http://localhost:8000/api/database/test-connection \
  -H "Content-Type: application/json" \
  -d '{
    "db_type": "mysql",
    "host": "localhost",
    "port": 3306,
    "username": "root",
    "password": "password",
    "database_name": "mydb"
  }'
```

### Chat Query

```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "show me total sales by category",
    "session_id": "user123"
  }'
```

## 🐛 Troubleshooting

### Port already in use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Database connection failed
- Check database server is running
- Verify credentials in frontend form
- Check firewall settings

## 📦 Dependencies

Utama:
- FastAPI 0.109.0
- Uvicorn 0.27.0
- SQLAlchemy 2.0.25
- PyMySQL 1.1.0
- psycopg2-binary 2.9.9
- pandas 2.2.0

Optional (LLM):
- llama-cpp-python 0.2.56
- torch 2.2.0

## 📄 License

MIT License
