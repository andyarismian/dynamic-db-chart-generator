# Redis Setup dan Multiple Database Connections

## Overview

Sistem ini menggunakan Redis untuk menyimpan konfigurasi database connections, memungkinkan multiple database connections secara bersamaan dengan session management.

## Fitur

- **Session-based connections**: Setiap koneksi database disimpan di Redis dengan session ID unik
- **Multiple connections**: Support multiple database connections secara bersamaan
- **Auto-expire**: Session otomatis expire setelah TTL (default: 1 jam)
- **Connection pooling**: Config disimpan di Redis untuk menghindari re-authentication
- **Secure**: Password tersimpan di Redis dengan TTL, tidak di localStorage browser

## Architecture

```
Frontend                Backend                 Redis
   |                       |                      |
   |-- Connect DB -------->|                      |
   |                       |-- Test Connection    |
   |                       |-- Generate Session   |
   |                       |-- Save Config ------>|
   |<-- Return Session ----|                      |
   |                       |                      |
   |-- Send Message ------>|                      |
   |   (with session_id)   |-- Get Config ------->|
   |                       |<-- Return Config ----|
   |                       |-- Execute Query      |
   |<-- Return Result -----|                      |
```

## Setup Redis

### Windows

**Option 1: Using Docker (Recommended)**

```powershell
# Pull Redis image
docker pull redis:latest

# Run Redis container
docker run -d `
  --name redis-db `
  -p 6379:6379 `
  redis:latest

# Verify Redis is running
docker ps
```

**Option 2: Using Windows Subsystem for Linux (WSL)**

```bash
# Install Redis in WSL
sudo apt update
sudo apt install redis-server

# Start Redis
sudo service redis-server start

# Check status
redis-cli ping
```

### Linux/macOS

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server
sudo systemctl start redis
sudo systemctl enable redis

# macOS with Homebrew
brew install redis
brew services start redis
```

### Verify Redis Installation

```bash
# Test Redis connection
redis-cli ping
# Should return: PONG

# Check Redis info
redis-cli info
```

## Configuration

### Backend Environment Variables

Update `.env` file di backend:

```env
# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
# Session TTL in seconds (default: 3600 = 1 hour)
DB_CONFIG_TTL=3600
```

### Install Dependencies

```powershell
# Backend
cd backend
pip install -r requirements.txt
```

## API Endpoints

### 1. Test Connection (tidak save ke Redis)
```
POST /api/database/test-connection
Body: {
  "db_type": "mysql",
  "host": "localhost",
  "port": 3306,
  "username": "root",
  "password": "password",
  "database_name": "mydb"
}

Response: {
  "success": true,
  "message": "Successfully connected..."
}
```

### 2. Connect and Save (save ke Redis, return session_id)
```
POST /api/database/connect
Body: {
  "db_type": "mysql",
  "host": "localhost",
  "port": 3306,
  "username": "root",
  "password": "password",
  "database_name": "mydb"
}

Response: {
  "success": true,
  "message": "Successfully connected...",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 3. Get Tables (menggunakan session_id)
```
GET /api/database/get-tables/{session_id}

Response: {
  "tables": ["users", "products", "orders"]
}
```

### 4. Send Chat Message (menggunakan session_id)
```
POST /api/chat/message
Body: {
  "message": "Tampilkan semua users",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}

Response: {
  "response": "Berikut adalah data yang Anda minta...",
  "query_type": "table",
  "table_data": {...},
  "sql_query": "SELECT * FROM users"
}
```

### 5. Disconnect (hapus dari Redis)
```
DELETE /api/database/disconnect/{session_id}

Response: {
  "success": true,
  "message": "Session disconnected successfully"
}
```

## Usage Flow

### Frontend Flow

1. **Test Connection**
   - User input database credentials
   - Click "Test Connection"
   - Backend test koneksi tanpa save ke Redis

2. **Connect & Save**
   - Click "Connect & Continue"
   - Backend save config ke Redis
   - Return session_id
   - Frontend save session_id ke localStorage

3. **Send Messages**
   - User send chat message
   - Frontend kirim message + session_id
   - Backend ambil config dari Redis menggunakan session_id
   - Execute query dan return result

4. **Disconnect**
   - Click "Disconnect"
   - Frontend call disconnect API
   - Backend hapus config dari Redis
   - Frontend clear localStorage

## Redis Data Structure

### Key Format
```
db_config:{session_id}
```

### Value Format (JSON)
```json
{
  "db_type": "mysql",
  "host": "localhost",
  "port": 3306,
  "username": "root",
  "password": "encrypted_password",
  "database_name": "mydb"
}
```

### TTL
- Default: 3600 seconds (1 hour)
- Auto-refresh pada setiap request
- Configurable via `DB_CONFIG_TTL` env variable

## Redis CLI Commands

### View All Sessions
```bash
redis-cli KEYS "db_config:*"
```

### View Specific Session
```bash
redis-cli GET "db_config:550e8400-e29b-41d4-a716-446655440000"
```

### Delete Session
```bash
redis-cli DEL "db_config:550e8400-e29b-41d4-a716-446655440000"
```

### Check TTL
```bash
redis-cli TTL "db_config:550e8400-e29b-41d4-a716-446655440000"
```

### Flush All Data (Development Only)
```bash
redis-cli FLUSHALL
```

## Testing Multiple Connections

```python
# Example: Connect to multiple databases
session1 = connect_db({
  "db_type": "mysql",
  "database_name": "db1"
})

session2 = connect_db({
  "db_type": "postgresql",
  "database_name": "db2"
})

session3 = connect_db({
  "db_type": "oracle",
  "database_name": "db3"
})

# All sessions stored in Redis independently
# Each session has its own TTL
# Auto-refresh TTL on each request
```

## Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "redis_connected": true,
  "active_sessions": 3,
  "llm_enabled": false,
  "debug": false
}
```

## Troubleshooting

### Redis Connection Failed

```python
Error: ConnectionRefusedError: [Errno 111] Connection refused
```

**Solution:**
- Check if Redis is running: `docker ps` or `redis-cli ping`
- Check REDIS_HOST and REDIS_PORT in .env
- Start Redis: `docker start redis-db`

### Session Not Found

```json
{
  "detail": "Session not found or expired. Please reconnect to database."
}
```

**Solution:**
- Session expired (TTL reached)
- Reconnect to database dari frontend
- Check Redis: `redis-cli GET "db_config:{session_id}"`

### Redis Memory Full

```
Error: OOM command not allowed when used memory > 'maxmemory'
```

**Solution:**
- Increase Redis maxmemory
- Clear old sessions: `redis-cli FLUSHDB`
- Configure eviction policy in redis.conf

## Security Considerations

1. **Password Storage**: Passwords tersimpan di Redis dengan TTL, lebih secure dibanding localStorage
2. **Session Expiry**: Auto-expire untuk security
3. **Redis Password**: Set REDIS_PASSWORD di production
4. **Network**: Gunakan Redis di private network, jangan expose ke public
5. **Encryption**: Consider Redis TLS di production

## Performance

- **Redis**: In-memory, very fast (< 1ms latency)
- **Session Reuse**: Tidak perlu re-authentication per request
- **Connection Pooling**: Redis manage connections efficiently
- **Scalability**: Support thousands of concurrent sessions

## Production Deployment

### Docker Compose
```yaml
services:
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --requirepass your_redis_password

volumes:
  redis_data:
```

### Environment Variables
```env
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=your_redis_password
DB_CONFIG_TTL=7200  # 2 hours
```
