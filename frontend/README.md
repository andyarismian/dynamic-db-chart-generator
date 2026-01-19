# Frontend - Vue3 Database to Chart Application

Aplikasi frontend untuk visualisasi data database secara dinamis menggunakan Vue3, Bootstrap, dan Chart.js.

## Fitur

- 🔌 Koneksi database (MySQL & PostgreSQL)
- 💬 Chat interface seperti ChatGPT
- 📊 Visualisasi data otomatis (chart & table)
- 🎨 UI responsive dengan Bootstrap 5
- 🔄 State management dengan Pinia
- 🐳 Docker ready

## Struktur Project

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── assets/
│   ├── components/
│   │   ├── ChatMessage.vue
│   │   ├── ChartDisplay.vue
│   │   └── TableDisplay.vue
│   ├── views/
│   │   ├── DatabaseConfig.vue
│   │   └── Chat.vue
│   ├── router/
│   │   └── index.js
│   ├── store/
│   │   └── index.js
│   ├── services/
│   │   └── api.js
│   ├── App.vue
│   └── main.js
├── docker-compose.yml
├── Dockerfile
├── nginx.conf
├── package.json
├── vite.config.js
└── .env
```

## Prerequisites

- Node.js 20+ atau Docker
- Backend API berjalan di port 8000

## Installation

### Option 1: Local Development

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

Aplikasi akan berjalan di: http://localhost:8080

### Option 2: Docker

```bash
# Build dan run dengan docker-compose
docker-compose up --build

# Stop
docker-compose down
```

## Environment Variables

File `.env`:
```env
FRONTEND_PORT=8080
VITE_API_URL=http://localhost:8000
BACKEND_URL=http://localhost:8000
NODE_ENV=development
```

## Penggunaan

1. **Konfigurasi Database**
   - Buka aplikasi di browser
   - Masukkan informasi koneksi database (host, port, username, password, database name)
   - Pilih tipe database (MySQL atau PostgreSQL)
   - Klik "Test Connection" untuk verifikasi
   - Klik "Connect & Continue" untuk lanjut ke chat

2. **Chat Interface**
   - Ketik pertanyaan dalam bahasa natural
   - Contoh: "Tampilkan semua data users", "Hitung total penjualan per bulan"
   - Bot akan memproses dan menampilkan hasil dalam bentuk chart atau table
   - Klik "Clear Chat" untuk menghapus riwayat

## Components

### Views
- **DatabaseConfig.vue**: Form konfigurasi database dengan validasi
- **Chat.vue**: Interface chat dengan support chart dan table

### Components
- **ChatMessage.vue**: Bubble chat untuk user dan bot
- **ChartDisplay.vue**: Visualisasi data dengan Chart.js (bar, line, pie)
- **TableDisplay.vue**: Tabel data dengan pagination

### Services
- **api.js**: Axios client untuk komunikasi dengan backend API

### Store
- **index.js**: Pinia store untuk state management (database config, chat history)

## Technologies

- Vue 3.4 - Progressive JavaScript Framework
- Vue Router 4.2 - Official router
- Pinia 2.1 - State management
- Bootstrap 5.3 - CSS Framework
- Chart.js 4.4 - Chart visualization
- Axios 1.6 - HTTP client
- Vite 5.0 - Build tool

## API Endpoints (Backend)

Frontend mengakses endpoint berikut:

```
POST /api/database/test-connection
POST /api/database/get-tables
POST /api/database/get-schema
POST /api/chat/message
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Troubleshooting

### Port sudah digunakan
```bash
# Ubah port di .env
FRONTEND_PORT=8081
```

### Backend tidak dapat diakses
```bash
# Pastikan backend berjalan
# Periksa URL di .env
VITE_API_URL=http://localhost:8000
```

### Docker network error
```bash
# Pastikan backend network sudah dibuat
cd backend
docker-compose up -d
```

## Development

```bash
# Install dependencies
npm install

# Run dev server with hot reload
npm run dev

# Lint and fix
npm run lint

# Format code
npm run format
```

## Production Build

```bash
# Build untuk production
npm run build

# Output akan ada di folder dist/
# Deploy folder dist/ ke web server (Nginx, Apache, dll)
```

## License

MIT

## Author

Vue3 + FastAPI Database to Chart Application
