<template>
  <div class="database-config">
    <!-- Form Connection - Di Atas -->
    <div class="row justify-content-center mb-4">
      <div class="col-md-10 col-lg-8">
        <div class="card shadow">
          <div class="card-header bg-primary text-white">
            <h4 class="mb-0">
              <i class="bi bi-database-gear"></i>
              Konfigurasi Database
            </h4>
          </div>
          <div class="card-body">
            <p class="text-muted">
              Masukkan informasi koneksi database Anda untuk memulai.
            </p>

            <!-- Alert Messages -->
            <div v-if="successMessage" class="alert alert-success alert-dismissible fade show" role="alert">
              <i class="bi bi-check-circle-fill"></i>
              {{ successMessage }}
              <button type="button" class="btn-close" @click="successMessage = ''"></button>
            </div>

            <div v-if="errorMessage" class="alert alert-danger alert-dismissible fade show" role="alert">
              <i class="bi bi-exclamation-triangle-fill"></i>
              {{ errorMessage }}
              <button type="button" class="btn-close" @click="errorMessage = ''"></button>
            </div>

            <form @submit.prevent="handleSubmit">
              <!-- Database Type -->
              <div class="mb-3">
                <label class="form-label">Tipe Database <span class="text-danger">*</span></label>
                <div>
                  <div class="form-check form-check-inline">
                    <input 
                      class="form-check-input" 
                      type="radio" 
                      id="mysql" 
                      value="mysql" 
                      v-model="form.db_type"
                      @change="updateDefaultPort"
                    >
                    <label class="form-check-label" for="mysql">
                      <i class="bi bi-server"></i> MySQL
                    </label>
                  </div>
                  <div class="form-check form-check-inline">
                    <input 
                      class="form-check-input" 
                      type="radio" 
                      id="postgresql" 
                      value="postgresql" 
                      v-model="form.db_type"
                      @change="updateDefaultPort"
                    >
                    <label class="form-check-label" for="postgresql">
                      <i class="bi bi-server"></i> PostgreSQL
                    </label>
                  </div>
                  <div class="form-check form-check-inline">
                    <input 
                      class="form-check-input" 
                      type="radio" 
                      id="oracle" 
                      value="oracle" 
                      v-model="form.db_type"
                      @change="updateDefaultPort"
                    >
                    <label class="form-check-label" for="oracle">
                      <i class="bi bi-server"></i> Oracle
                    </label>
                  </div>
                </div>
              </div>

              <div class="row">
                <!-- Host -->
                <div class="col-md-6 mb-3">
                  <label for="host" class="form-label">Host <span class="text-danger">*</span></label>
                  <input 
                    type="text" 
                    class="form-control" 
                    id="host" 
                    v-model="form.host"
                    placeholder="localhost atau 127.0.0.1"
                    required
                  >
                </div>

                <!-- Port -->
                <div class="col-md-6 mb-3">
                  <label for="port" class="form-label">Port <span class="text-danger">*</span></label>
                  <input 
                    type="number" 
                    class="form-control" 
                    id="port" 
                    v-model.number="form.port"
                    placeholder="3306, 5432, atau 1521"
                    required
                  >
                  <small class="form-text text-muted">
                    Default: MySQL (3306), PostgreSQL (5432), Oracle (1521)
                  </small>
                </div>
              </div>

              <div class="row">
                <!-- Username -->
                <div class="col-md-6 mb-3">
                  <label for="username" class="form-label">Username <span class="text-danger">*</span></label>
                  <input 
                    type="text" 
                    class="form-control" 
                    id="username" 
                    v-model="form.username"
                    placeholder="root atau postgres"
                    required
                    autocomplete="username"
                  >
                </div>

                <!-- Password -->
                <div class="col-md-6 mb-3">
                  <label for="password" class="form-label">Password <span class="text-danger">*</span></label>
                  <div class="input-group">
                    <input 
                      :type="showPassword ? 'text' : 'password'" 
                      class="form-control" 
                      id="password" 
                      v-model="form.password"
                      placeholder="Masukkan password"
                      required
                      autocomplete="current-password"
                    >
                    <button 
                      class="btn btn-outline-secondary" 
                      type="button"
                      @click="showPassword = !showPassword"
                      :title="showPassword ? 'Sembunyikan password' : 'Tampilkan password'"
                    >
                      <i :class="showPassword ? 'bi bi-eye-slash-fill' : 'bi bi-eye-fill'"></i>
                    </button>
                  </div>
                </div>
              </div>

              <!-- Database Name -->
              <div class="mb-3">
                <label for="database_name" class="form-label">Nama Database <span class="text-danger">*</span></label>
                <input 
                  type="text" 
                  class="form-control" 
                  id="database_name" 
                  v-model="form.database_name"
                  placeholder="my_database"
                  required
                >
              </div>

              <!-- Buttons -->
              <div class="d-flex gap-2">
                <button 
                  type="button" 
                  class="btn btn-outline-primary flex-fill"
                  @click="testConnection"
                  :disabled="loading"
                >
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="bi bi-plug"></i>
                  {{ loading ? 'Testing...' : 'Test Connection' }}
                </button>

                <button 
                  type="submit" 
                  class="btn btn-primary flex-fill"
                  :disabled="loading || !connectionTested"
                >
                  <i class="bi bi-arrow-right-circle"></i>
                  Connect & Continue
                </button>
              </div>
            </form>

            <div class="mt-3 text-center">
              <small class="text-muted">
                <i class="bi bi-shield-check"></i>
                Kredensial Anda akan disimpan secara lokal dan aman
              </small>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Connected Databases List - Di Bawah -->
    <div class="row justify-content-center" v-if="connectedDatabases.length > 0">
      <div class="col-md-10 col-lg-8">
        <div class="card shadow">
          <div class="card-header bg-success text-white">
            <h5 class="mb-0">
              <i class="bi bi-check-circle"></i>
              Connected Databases
            </h5>
          </div>
          <div class="card-body p-0">
            <div class="list-group list-group-flush">
              <div 
                v-for="(db, index) in connectedDatabases" 
                :key="index"
                class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
              >
                <div class="d-flex align-items-center">
                  <div class="db-icon me-3">
                    <i class="bi bi-database-fill" :class="getDbIconClass(db.db_type)"></i>
                  </div>
                  <div>
                    <h6 class="mb-1">{{ db.database_name }}</h6>
                    <small class="text-muted">
                      <span class="badge bg-secondary me-2">{{ db.db_type }}</span>
                      {{ db.username }}@{{ db.host }}:{{ db.port }}
                    </small>
                  </div>
                </div>
                <div>
                  <button 
                    class="btn btn-sm btn-outline-primary me-2"
                    @click="useConnection(db)"
                    title="Gunakan koneksi ini"
                  >
                    <i class="bi bi-arrow-right-circle"></i>
                  </button>
                  <button 
                    class="btn btn-sm btn-outline-danger"
                    @click="removeConnection(index)"
                    title="Hapus koneksi"
                  >
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDatabaseStore } from '../store'
import api from '../services/api'

export default {
  name: 'DatabaseConfig',
  setup() {
    const router = useRouter()
    const store = useDatabaseStore()

    const form = ref({
      db_type: 'mysql',
      host: 'localhost',
      port: 3306,
      username: '',
      password: '',
      database_name: ''
    })

    const showPassword = ref(false)
    const loading = ref(false)
    const connectionTested = ref(false)
    const successMessage = ref('')
    const errorMessage = ref('')
    const connectedDatabases = ref([])

    // Load connected databases from localStorage
    const loadConnectedDatabases = () => {
      const saved = localStorage.getItem('connected_databases')
      if (saved) {
        try {
          connectedDatabases.value = JSON.parse(saved)
        } catch (e) {
          console.error('Failed to parse connected databases:', e)
          connectedDatabases.value = []
        }
      }
    }

    // Save connected databases to localStorage
    const saveConnectedDatabases = () => {
      localStorage.setItem('connected_databases', JSON.stringify(connectedDatabases.value))
    }

    const updateDefaultPort = () => {
      if (form.value.db_type === 'mysql') {
        form.value.port = 3306
      } else if (form.value.db_type === 'postgresql') {
        form.value.port = 5432
      } else if (form.value.db_type === 'oracle') {
        form.value.port = 1521
      }
    }

    const testConnection = async () => {
      loading.value = true
      errorMessage.value = ''
      successMessage.value = ''
      connectionTested.value = false

      try {
        const response = await api.testConnection(form.value)
        
        if (response.success) {
          successMessage.value = 'Koneksi berhasil! Database dapat diakses.'
          connectionTested.value = true
        } else {
          errorMessage.value = response.message || 'Koneksi gagal. Periksa kembali konfigurasi Anda.'
        }
      } catch (error) {
        if (error.response?.data?.detail) {
          errorMessage.value = error.response.data.detail
        } else {
          errorMessage.value = 'Tidak dapat terhubung ke server backend. Pastikan backend berjalan.'
        }
      } finally {
        loading.value = false
      }
    }

    const handleSubmit = async () => {
      if (!connectionTested.value) {
        errorMessage.value = 'Silakan test koneksi terlebih dahulu sebelum melanjutkan.'
        return
      }

      loading.value = true
      errorMessage.value = ''

      try {
        // Connect and save to Redis
        const response = await api.connectDatabase(form.value)
        
        if (response.success && response.session_id) {
          // Save to store
          store.setDatabaseConfig(form.value)
          store.setSessionId(response.session_id)
          store.setConnected(true)

          // Add to connected databases list (without password for display)
          const dbInfo = {
            db_type: form.value.db_type,
            host: form.value.host,
            port: form.value.port,
            username: form.value.username,
            database_name: form.value.database_name,
            password: form.value.password, // Store for reuse
            session_id: response.session_id,
            connected_at: new Date().toISOString()
          }
          
          // Check if already exists
          const existingIndex = connectedDatabases.value.findIndex(
            db => db.host === dbInfo.host && 
                  db.port === dbInfo.port && 
                  db.database_name === dbInfo.database_name
          )
          
          if (existingIndex >= 0) {
            connectedDatabases.value[existingIndex] = dbInfo
          } else {
            connectedDatabases.value.unshift(dbInfo)
          }
          
          saveConnectedDatabases()

          // Navigate to chat
          router.push({ name: 'Chat' })
        } else {
          errorMessage.value = 'Gagal menyimpan konfigurasi database.'
        }
      } catch (error) {
        if (error.response?.data?.detail) {
          errorMessage.value = error.response.data.detail
        } else {
          errorMessage.value = 'Tidak dapat menyimpan konfigurasi. Pastikan Redis dan backend berjalan.'
        }
      } finally {
        loading.value = false
      }
    }

    const getDbIconClass = (dbType) => {
      const colorMap = {
        mysql: 'text-info',
        postgresql: 'text-primary',
        oracle: 'text-danger'
      }
      return colorMap[dbType] || 'text-secondary'
    }

    const useConnection = async (db) => {
      // Use existing connection
      form.value = {
        db_type: db.db_type,
        host: db.host,
        port: db.port,
        username: db.username,
        password: db.password,
        database_name: db.database_name
      }
      
      // Auto connect
      await handleSubmit()
    }

    const removeConnection = (index) => {
      if (confirm('Hapus koneksi database ini?')) {
        connectedDatabases.value.splice(index, 1)
        saveConnectedDatabases()
      }
    }

    onMounted(() => {
      loadConnectedDatabases()
    })

    return {
      form,
      showPassword,
      loading,
      connectionTested,
      successMessage,
      errorMessage,
      connectedDatabases,
      updateDefaultPort,
      testConnection,
      handleSubmit,
      getDbIconClass,
      useConnection,
      removeConnection
    }
  }
}
</script>

<style scoped>
.database-config {
  padding: 2rem 0;
}

.card {
  border: none;
  border-radius: 1rem;
}

.card-header {
  border-top-left-radius: 1rem;
  border-top-right-radius: 1rem;
  padding: 1.5rem;
}

.form-label {
  font-weight: 500;
}

.text-danger {
  color: #dc3545;
}

.alert {
  border-radius: 0.5rem;
}

.db-icon {
  font-size: 2rem;
}

.list-group-item {
  transition: all 0.2s;
}

.list-group-item:hover {
  background-color: #f8f9fa;
}

.badge {
  text-transform: uppercase;
  font-size: 0.7rem;
}
</style>
