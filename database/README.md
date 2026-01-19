# Database Setup

Folder ini berisi konfigurasi Docker untuk database PostgreSQL dan MySQL dengan sample data.

## 📁 Struktur

```
database/
├── postgresql/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── .env
│   └── init/
│       └── 01-init.sql
└── mysql/
    ├── Dockerfile
    ├── docker-compose.yml
    ├── .env
    └── init/
        └── 01-init.sql
```

## 🚀 Cara Menggunakan

### PostgreSQL

```bash
cd database/postgresql
docker-compose up -d
```

**Connection Details:**
- Host: `localhost`
- Port: `5432`
- Database: `testdb`
- Username: `postgres`
- Password: `postgres`

### MySQL

```bash
cd database/mysql
docker-compose up -d
```

**Connection Details:**
- Host: `localhost`
- Port: `3306`
- Database: `testdb`
- Username: `root`
- Password: `root`

## 📊 Sample Data

Kedua database sudah dilengkapi dengan sample data:

### Tables:
1. **products** - Daftar produk dengan kategori, harga, dan stok
2. **sales** - Data penjualan produk

### Views:
- **sales_summary** - Summary penjualan per kategori

### Sample Queries untuk Testing:

```sql
-- Total penjualan per kategori
SELECT * FROM sales_summary;

-- 10 produk terlaris
SELECT p.name, SUM(s.quantity) as total_sold
FROM sales s
JOIN products p ON s.product_id = p.id
GROUP BY p.id, p.name
ORDER BY total_sold DESC
LIMIT 10;

-- Revenue per bulan
SELECT 
    DATE_FORMAT(sale_date, '%Y-%m') as month,
    SUM(total_amount) as revenue
FROM sales
GROUP BY month;
```

## 🛑 Stop Database

```bash
# PostgreSQL
cd database/postgresql
docker-compose down

# MySQL
cd database/mysql
docker-compose down
```

## 🗑️ Remove Data (Reset Database)

```bash
# PostgreSQL
docker-compose down -v

# MySQL
docker-compose down -v
```

## ⚙️ Configuration

Edit file `.env` di masing-masing folder untuk mengubah konfigurasi:

**PostgreSQL (.env):**
```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=testdb
POSTGRES_PORT=5432
```

**MySQL (.env):**
```env
MYSQL_ROOT_PASSWORD=root
MYSQL_DATABASE=testdb
MYSQL_USER=user
MYSQL_PASSWORD=password
MYSQL_PORT=3306
```

## 📝 Custom Init Scripts

Tambahkan file SQL di folder `init/` untuk menambah data atau schema:
- File akan dieksekusi secara alfabetis
- Format: `01-init.sql`, `02-additional-data.sql`, dll.

## 🔍 Troubleshooting

### Port sudah digunakan
```bash
# Windows - Check port
netstat -ano | findstr :5432
netstat -ano | findstr :3306

# Kill process
taskkill /PID <process_id> /F
```

### Container tidak bisa start
```bash
# Check logs
docker-compose logs

# Rebuild container
docker-compose up --build
```

## 🌐 Network

Kedua database menggunakan network `db_network`. Untuk menghubungkan dengan backend:

```yaml
# Di backend/docker-compose.yml
networks:
  - db_network

networks:
  db_network:
    external: true
```
