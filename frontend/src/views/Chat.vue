<template>
  <div class="chat-view">
    <!-- Top Bar - Database Info -->
    <div class="card mb-3">
      <div class="card-body py-2">
        <div class="row align-items-center">
          <div class="col">
            <span class="badge bg-success me-2">
              <i class="bi bi-circle-fill"></i> Connected
            </span>
            <strong>{{ databaseInfo }}</strong>
            <small class="text-muted ms-2">({{ dbConfig.db_type }})</small>
          </div>
          <div class="col-auto">
            <button class="btn btn-sm btn-outline-danger" @click="handleDisconnect">
              <i class="bi bi-power"></i>
              Disconnect
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Chat Container -->
    <div class="row">
      <div class="col-12">
        <div class="card chat-card">
          <div class="card-body">
            <!-- Chat Messages -->
            <div class="chat-messages" ref="chatContainer">
              <!-- Welcome Message -->
              <div v-if="messages.length === 0" class="text-center text-muted py-5">
                <i class="bi bi-chat-dots" style="font-size: 3rem;"></i>
                <h5 class="mt-3">Mulai Percakapan</h5>
                <p>Tanyakan tentang data Anda dalam bahasa natural</p>
                <div class="example-queries">
                  <p class="mb-2"><strong>Contoh:</strong></p>
                  <button 
                    v-for="example in exampleQueries" 
                    :key="example"
                    class="btn btn-sm btn-outline-primary m-1"
                    @click="inputMessage = example"
                  >
                    {{ example }}
                  </button>
                </div>
              </div>

              <!-- Message List -->
              <div v-for="(message, index) in messages" :key="index">
                <ChatMessage :message="message" />
                
                <!-- Chart Display -->
                <ChartDisplay 
                  v-if="message.chartData" 
                  :chartData="message.chartData" 
                />

                <!-- Table Display -->
                <TableDisplay 
                  v-if="message.tableData" 
                  :tableData="message.tableData" 
                />
              </div>

              <!-- Loading Indicator -->
              <div v-if="loading" class="text-center my-3">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
                <p class="text-muted mt-2">Memproses query...</p>
              </div>
            </div>

            <!-- Input Area -->
            <div class="chat-input mt-3">
              <!-- Reconnect Alert -->
              <div v-if="showReconnectButton" class="alert alert-warning d-flex align-items-center justify-content-between mb-3" role="alert">
                <div>
                  <i class="bi bi-exclamation-triangle-fill me-2"></i>
                  <strong>Session Expired!</strong> Koneksi database telah berakhir.
                </div>
                <button 
                  class="btn btn-warning btn-sm"
                  @click="handleReconnect"
                  :disabled="loading"
                >
                  <i class="bi bi-arrow-clockwise"></i>
                  Reconnect
                </button>
              </div>
              
              <div class="input-group">
                <input
                  type="text"
                  class="form-control"
                  placeholder="Ketik pertanyaan Anda... (contoh: tampilkan semua data users)"
                  v-model="inputMessage"
                  @keypress.enter="sendMessage"
                  :disabled="loading"
                >
                <button 
                  class="btn btn-primary"
                  type="button"
                  @click="sendMessage"
                  :disabled="loading || !inputMessage.trim()"
                >
                  <i class="bi bi-send-fill"></i>
                  Send
                </button>
              </div>
              <div class="mt-2">
                <button 
                  class="btn btn-sm btn-outline-secondary me-2"
                  @click="clearChat"
                  :disabled="messages.length === 0"
                >
                  <i class="bi bi-trash"></i>
                  Clear Chat
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useDatabaseStore } from '../store'
import api from '../services/api'
import ChatMessage from '../components/ChatMessage.vue'
import ChartDisplay from '../components/ChartDisplay.vue'
import TableDisplay from '../components/TableDisplay.vue'

export default {
  name: 'Chat',
  components: {
    ChatMessage,
    ChartDisplay,
    TableDisplay
  },
  setup() {
    const router = useRouter()
    const store = useDatabaseStore()

    const inputMessage = ref('')
    const loading = ref(false)
    const chatContainer = ref(null)
    const showReconnectButton = ref(false)

    const exampleQueries = ref([
      'List semua table yang tersedia',
      'Tampilkan struktur table dc_log',
      'Tampilkan data dc_log dalam bentuk chart pie berdasarkan du_pengguna',
      'Hitung jumlah pengguna login hari ini dan kelompokan berdasarkan du_pengguna',
      'Tampilkan data terbaru dari dc_log',
      'Gabung dc_log dan dr_pengguna berdasarkan id_pengguna',
      'Hitung jumlah login per divisi gabung dc_log dan dr_pengguna',
      'Berapa total penjualan per bulan?'
    ])

    const messages = computed(() => store.getChatHistory)
    const dbConfig = computed(() => store.getDatabaseConfig)
    const sessionId = computed(() => store.getSessionId)
    const databaseInfo = computed(() => {
      if (dbConfig.value) {
        return `${dbConfig.value.host}/${dbConfig.value.database_name}`
      }
      return ''
    })

    const scrollToBottom = () => {
      nextTick(() => {
        if (chatContainer.value) {
          chatContainer.value.scrollTop = chatContainer.value.scrollHeight
        }
      })
    }

    const sendMessage = async () => {
      if (!inputMessage.value.trim() || loading.value) return

      // Check if session_id exists
      if (!sessionId.value) {
        const errorMsg = {
          text: 'Session tidak ditemukan. Silakan reconnect ke database.',
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        store.addChatMessage(errorMsg)
        return
      }

      const userMessage = {
        text: inputMessage.value,
        sender: 'user',
        timestamp: new Date().toISOString()
      }

      // Add user message to store
      store.addChatMessage(userMessage)
      scrollToBottom()

      // Clear input
      const message = inputMessage.value
      inputMessage.value = ''
      loading.value = true

      try {
        // Send to API with session_id
        const response = await api.sendChatMessage(message, sessionId.value)

        // Process response
        const botMessage = {
          text: response.response || 'Query berhasil dijalankan.',
          sender: 'bot',
          timestamp: new Date().toISOString(),
          chartData: response.chart_data || null,
          tableData: response.table_data || null
        }

        store.addChatMessage(botMessage)
        scrollToBottom()

      } catch (error) {
        // Check if session expired
        const errorText = error.response?.data?.detail || error.response?.data?.response || 'Maaf, terjadi kesalahan saat memproses permintaan Anda.'
        
        if (errorText.includes('Session tidak ditemukan') || errorText.includes('expired')) {
          showReconnectButton.value = true
        }
        
        // Error message
        const errorMsg = {
          text: errorText,
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        store.addChatMessage(errorMsg)
        scrollToBottom()
      } finally {
        loading.value = false
      }
    }

    const clearChat = () => {
      if (confirm('Apakah Anda yakin ingin menghapus semua riwayat chat?')) {
        store.clearChat()
      }
    }

    const handleReconnect = async () => {
      loading.value = true
      try {
        // Get db config from store
        const config = dbConfig.value
        if (!config) {
          throw new Error('Database configuration not found')
        }

        // Reconnect to database
        const response = await api.connectDatabase(config)
        
        // Update session_id
        store.setSessionId(response.session_id)
        showReconnectButton.value = false
        
        // Success message
        const successMsg = {
          text: '✅ Koneksi berhasil dipulihkan! Silakan kirim pesan Anda.',
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        store.addChatMessage(successMsg)
        scrollToBottom()
        
      } catch (error) {
        const errorMsg = {
          text: '❌ Gagal reconnect: ' + (error.response?.data?.detail || error.message),
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        store.addChatMessage(errorMsg)
        scrollToBottom()
      } finally {
        loading.value = false
      }
    }

    const handleDisconnect = async () => {
      if (confirm('Apakah Anda yakin ingin disconnect dari database?')) {
        try {
          // Disconnect from Redis if session_id exists
          if (sessionId.value) {
            await api.disconnectDatabase(sessionId.value)
          }
        } catch (error) {
          console.error('Error disconnecting from Redis:', error)
        } finally {
          // Always clear local storage
          store.disconnect()
          router.push({ name: 'DatabaseConfig' })
        }
      }
    }

    onMounted(() => {
      // Load chat history from store
      store.loadFromStorage()
      scrollToBottom()
    })

    return {
      inputMessage,
      loading,
      messages,
      dbConfig,
      sessionId,
      databaseInfo,
      chatContainer,
      exampleQueries,
      showReconnectButton,
      sendMessage,
      clearChat,
      handleReconnect,
      handleDisconnect
    }
  }
}
</script>

<style scoped>
.chat-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem;
}

.chat-card {
  height: calc(100vh - 250px);
  min-height: 500px;
  display: flex;
  flex-direction: column;
}

.chat-card .card-body {
  display: flex;
  flex-direction: column;
  padding: 1.5rem;
  height: 100%;
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  background-color: #f8f9fa;
  border-radius: 0.5rem;
  margin-bottom: 1rem;
  min-height: 0;
}

.chat-input {
  flex-shrink: 0;
  border-top: 1px solid #dee2e6;
  padding-top: 1rem;
  background-color: white;
}

.example-queries {
  margin-top: 1rem;
}

/* Scrollbar styling */
.chat-messages::-webkit-scrollbar {
  width: 8px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 10px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 10px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style>
