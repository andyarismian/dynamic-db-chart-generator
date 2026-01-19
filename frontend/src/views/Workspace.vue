<template>
  <div class="workspace">
    <!-- Left Panel - Chat -->
    <div class="left-panel">
      <div class="chat-container">
        <!-- Active Database Selector -->
        <div class="card mb-3">
          <div class="card-body py-2">
            <div class="d-flex align-items-center justify-content-between">
              <div class="flex-grow-1">
                <label class="form-label mb-1 small">Active Database:</label>
                <select 
                  class="form-select form-select-sm"
                  v-model="activeSessionId"
                  @change="switchDatabase"
                  :disabled="connections.length === 0"
                >
                  <option value="" disabled>Select database...</option>
                  <option 
                    v-for="conn in connections" 
                    :key="conn.sessionId" 
                    :value="conn.sessionId"
                  >
                    {{ conn.label || `${conn.config.db_type.toUpperCase()} - ${conn.config.database_name}` }} ({{ conn.config.host }})
                  </option>
                </select>
              </div>
              <div class="ms-2">
                <button 
                  class="btn btn-sm btn-success"
                  @click="showRightPanel = true"
                  title="Add New Connection"
                >
                  <i class="bi bi-plus-circle"></i>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Chat Messages -->
        <div class="card chat-card">
          <div class="card-body">
            <div class="chat-messages" ref="chatContainer">
              <!-- Welcome Message -->
              <div v-if="messages.length === 0" class="text-center text-muted py-5">
                <i class="bi bi-chat-dots" style="font-size: 3rem;"></i>
                <h5 class="mt-3">Mulai Percakapan</h5>
                <p v-if="connections.length === 0">
                  Tambahkan koneksi database terlebih dahulu →
                </p>
                <p v-else>
                  Tanyakan tentang data Anda dalam bahasa natural
                </p>
                <div class="example-queries" v-if="connections.length > 0">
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
              <div class="input-group">
                <input
                  type="text"
                  class="form-control"
                  placeholder="Ketik pertanyaan Anda... (contoh: tampilkan semua data users)"
                  v-model="inputMessage"
                  @keypress.enter="sendMessage"
                  :disabled="loading || !activeSessionId"
                >
                <button 
                  class="btn btn-primary"
                  type="button"
                  @click="sendMessage"
                  :disabled="loading || !inputMessage.trim() || !activeSessionId"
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

    <!-- Right Panel - Database Connections -->
    <div class="right-panel" :class="{ 'show': showRightPanel }">
      <div class="panel-header">
        <h5 class="mb-0">
          <i class="bi bi-database-gear"></i>
          Database Connections
        </h5>
        <button 
          class="btn btn-sm btn-light d-md-none"
          @click="showRightPanel = false"
        >
          <i class="bi bi-x-lg"></i>
        </button>
      </div>

      <div class="panel-body">
        <!-- Add New Connection Form -->
        <div class="card mb-3">
          <div 
            class="card-header bg-light d-flex justify-content-between align-items-center" 
            style="cursor: pointer;"
            @click="showAddForm = !showAddForm"
          >
            <h6 class="mb-0">Add New Connection</h6>
            <i :class="showAddForm ? 'bi bi-chevron-up' : 'bi bi-chevron-down'"></i>
          </div>
          <div class="card-body" v-show="showAddForm">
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

            <form @submit.prevent="handleConnect">
              <!-- Database Type -->
              <div class="mb-3">
                <label class="form-label">Type <span class="text-danger">*</span></label>
                <select class="form-select form-select-sm" v-model="form.db_type" @change="updateDefaultPort">
                  <option value="mysql">MySQL</option>
                  <option value="postgresql">PostgreSQL</option>
                  <option value="oracle">Oracle</option>
                </select>
              </div>

              <!-- Host -->
              <div class="mb-3">
                <label class="form-label">Host <span class="text-danger">*</span></label>
                <input 
                  type="text" 
                  class="form-control form-control-sm" 
                  v-model="form.host"
                  placeholder="localhost"
                  required
                >
              </div>

              <!-- Port -->
              <div class="mb-3">
                <label class="form-label">Port <span class="text-danger">*</span></label>
                <input 
                  type="number" 
                  class="form-control form-control-sm" 
                  v-model.number="form.port"
                  required
                >
              </div>

              <!-- Username -->
              <div class="mb-3">
                <label class="form-label">Username <span class="text-danger">*</span></label>
                <input 
                  type="text" 
                  class="form-control form-control-sm" 
                  v-model="form.username"
                  required
                  autocomplete="username"
                  placeholder="e.g., root, admin"
                >
              </div>

              <!-- Password -->
              <div class="mb-3">
                <label class="form-label">Password <span class="text-danger">*</span></label>
                <div class="input-group input-group-sm">
                  <input 
                    :type="showPassword ? 'text' : 'password'" 
                    class="form-control" 
                    v-model="form.password"
                    required
                    autocomplete="current-password"
                    placeholder="Your database password"
                  >
                  <button 
                    class="btn btn-outline-secondary" 
                    type="button"
                    @click="showPassword = !showPassword"
                  >
                    <i :class="showPassword ? 'bi bi-eye-slash' : 'bi bi-eye'"></i>
                  </button>
                </div>
              </div>

              <!-- Database Name -->
              <div class="mb-3">
                <label class="form-label">Database <span class="text-danger">*</span></label>
                <input 
                  type="text" 
                  class="form-control form-control-sm" 
                  v-model="form.database_name"
                  placeholder="e.g., production_db, staging_db"
                  required
                >
                <small class="form-text text-muted">
                  Use descriptive names to distinguish multiple connections
                </small>
              </div>

              <!-- Connection Label (Optional) -->
              <div class="mb-3">
                <label class="form-label">Label (Optional)</label>
                <input 
                  type="text" 
                  class="form-control form-control-sm" 
                  v-model="form.connection_label"
                  placeholder="e.g., Production, Staging, Reports"
                >
                <small class="form-text text-muted">
                  Custom label to identify this connection
                </small>
              </div>

              <!-- Buttons -->
              <div class="d-grid gap-2">
                <button 
                  type="button" 
                  class="btn btn-sm btn-outline-primary"
                  @click="testConnection"
                  :disabled="connectLoading"
                >
                  <span v-if="connectLoading" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="bi bi-plug"></i>
                  {{ connectLoading ? 'Testing...' : 'Test Connection' }}
                </button>

                <button 
                  type="submit" 
                  class="btn btn-sm btn-primary"
                  :disabled="connectLoading || !connectionTested"
                >
                  <i class="bi bi-plus-circle"></i>
                  Connect & Add
                </button>
              </div>
            </form>
          </div>
        </div>

        <!-- Connection List -->
        <div class="mb-3" v-if="connections.length > 0">
          <h6 class="border-bottom pb-2">Active Connections ({{ connections.length }})</h6>
          
          <div 
            v-for="conn in connections" 
            :key="conn.sessionId"
            class="connection-item"
            :class="{ 'active': conn.sessionId === activeSessionId }"
          >
            <div class="d-flex align-items-start">
              <div class="flex-grow-1">
                <div class="d-flex align-items-center">
                  <span class="badge me-2" :class="{
                    'bg-primary': conn.config.db_type === 'mysql',
                    'bg-info': conn.config.db_type === 'postgresql',
                    'bg-warning': conn.config.db_type === 'oracle'
                  }">
                    {{ conn.config.db_type.toUpperCase() }}
                  </span>
                  <small class="text-muted">{{ conn.connectedAt }}</small>
                </div>
                <div class="mt-1">
                  <strong>{{ conn.label || conn.config.database_name }}</strong>
                  <span v-if="conn.label" class="small text-muted"> ({{ conn.config.database_name }})</span>
                </div>
                <div class="small text-muted">
                  {{ conn.config.host }}:{{ conn.config.port }}
                </div>
              </div>
              <div class="ms-2 d-flex gap-1">
                <button 
                  class="btn btn-sm btn-outline-warning"
                  @click="reconnectDatabase(conn)"
                  title="Reconnect"
                >
                  <i class="bi bi-arrow-clockwise"></i>
                </button>
                <button 
                  class="btn btn-sm btn-outline-danger"
                  @click="disconnectDatabase(conn.sessionId)"
                  title="Disconnect"
                >
                  <i class="bi bi-x-circle"></i>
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
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useDatabaseStore } from '../store'
import api from '../services/api'
import ChatMessage from '../components/ChatMessage.vue'
import ChartDisplay from '../components/ChartDisplay.vue'
import TableDisplay from '../components/TableDisplay.vue'

export default {
  name: 'Workspace',
  components: {
    ChatMessage,
    ChartDisplay,
    TableDisplay
  },
  setup() {
    const store = useDatabaseStore()

    // State
    const showRightPanel = ref(window.innerWidth >= 768)
    const connections = ref([])
    const activeSessionId = ref('')
    const chatHistories = ref({}) // Store chat history per session
    
    // Chat state
    const inputMessage = ref('')
    const loading = ref(false)
    const chatContainer = ref(null)
    
    // Connection form state
    const form = ref({
      db_type: 'mysql',
      host: 'localhost',
      port: 3306,
      username: '',
      password: '',
      database_name: '',
      connection_label: ''
    })
    
    const showPassword = ref(false)
    const connectLoading = ref(false)
    const connectionTested = ref(false)
    const successMessage = ref('')
    const errorMessage = ref('')
    const showAddForm = ref(false) // Accordion state

    const exampleQueries = ref([
      'List semua table yang tersedia',
      'Tampilkan struktur table {nama table}',
      'Tampilkan data {nama table} dalam bentuk chart pie berdasarkan {nama field/header}',
      'Hitung jumlah pengguna login hari ini dan kelompokan berdasarkan {nama field/header}',
      'Tampilkan data terbaru dari {nama table}',
      'Gabung {table1} dan {table2} berdasarkan {nama field}',
      'Hitung jumlah per {field} dengan gabung {table1} dan {table2}'
    ])

    // Computed
    const messages = computed(() => {
      if (!activeSessionId.value) return []
      return chatHistories.value[activeSessionId.value] || []
    })

    // Methods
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
      connectLoading.value = true
      errorMessage.value = ''
      successMessage.value = ''
      connectionTested.value = false

      try {
        const response = await api.testConnection(form.value)
        
        if (response.success) {
          successMessage.value = 'Connection successful!'
          connectionTested.value = true
        } else {
          errorMessage.value = response.message || 'Connection failed.'
        }
      } catch (error) {
        if (error.response?.data?.detail) {
          errorMessage.value = error.response.data.detail
        } else {
          errorMessage.value = 'Cannot connect to backend server.'
        }
      } finally {
        connectLoading.value = false
      }
    }

    const handleConnect = async () => {
      if (!connectionTested.value) {
        errorMessage.value = 'Please test connection first.'
        return
      }

      connectLoading.value = true
      errorMessage.value = ''

      try {
        const response = await api.connectDatabase(form.value)
        
        if (response.success && response.session_id) {
          // Add to connections list
          connections.value.push({
            sessionId: response.session_id,
            config: { ...form.value },
            label: form.value.connection_label || null,
            connectedAt: new Date().toLocaleTimeString()
          })

          // Initialize chat history for this session
          chatHistories.value[response.session_id] = []

          // Set as active
          activeSessionId.value = response.session_id

          // Save to localStorage
          saveConnectionsToStorage()

          // Clear form
          form.value = {
            db_type: 'mysql',
            host: 'localhost',
            port: 3306,
            username: '',
            password: '',
            database_name: '',
            connection_label: ''
          }
          connectionTested.value = false
          successMessage.value = 'Database connected successfully!'

          // Hide panel on mobile
          if (window.innerWidth < 768) {
            showRightPanel.value = false
          }

          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        if (error.response?.data?.detail) {
          errorMessage.value = error.response.data.detail
        } else {
          errorMessage.value = 'Failed to save configuration.'
        }
      } finally {
        connectLoading.value = false
      }
    }

    const disconnectDatabase = async (sessionId) => {
      if (!confirm('Are you sure you want to disconnect this database?')) {
        return
      }

      try {
        await api.disconnectDatabase(sessionId)
      } catch (error) {
        console.error('Error disconnecting from Redis:', error)
      }

      // Remove from connections list
      connections.value = connections.value.filter(conn => conn.sessionId !== sessionId)

      // Remove chat history
      delete chatHistories.value[sessionId]

      // If active session, switch to first available or clear
      if (activeSessionId.value === sessionId) {
        activeSessionId.value = connections.value.length > 0 ? connections.value[0].sessionId : ''
      }

      saveConnectionsToStorage()
    }

    const reconnectDatabase = async (conn) => {
      const reconnectingMsg = {
        text: `🔄 Reconnecting to ${conn.config.database_name}...`,
        sender: 'bot',
        timestamp: new Date().toISOString()
      }
      
      if (!chatHistories.value[conn.sessionId]) {
        chatHistories.value[conn.sessionId] = []
      }
      chatHistories.value[conn.sessionId].push(reconnectingMsg)
      scrollToBottom()

      try {
        // Reconnect using existing config
        const response = await api.connectDatabase(conn.config)
        
        if (response.success && response.session_id) {
          // Update session ID
          const oldSessionId = conn.sessionId
          conn.sessionId = response.session_id
          
          // Move chat history to new session
          chatHistories.value[response.session_id] = chatHistories.value[oldSessionId] || []
          delete chatHistories.value[oldSessionId]
          
          // Update connected time
          conn.connectedAt = new Date().toLocaleTimeString()
          
          // Update active session if it was the active one
          if (activeSessionId.value === oldSessionId) {
            activeSessionId.value = response.session_id
          }
          
          // Save to storage
          saveConnectionsToStorage()
          
          // Success message
          const successMsg = {
            text: `✅ Reconnected successfully to ${conn.config.database_name}!`,
            sender: 'bot',
            timestamp: new Date().toISOString()
          }
          chatHistories.value[response.session_id].push(successMsg)
          scrollToBottom()
        }
      } catch (error) {
        const errorMsg = {
          text: `❌ Reconnection failed: ${error.response?.data?.detail || error.message}`,
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        chatHistories.value[conn.sessionId].push(errorMsg)
        scrollToBottom()
      }
    }

    const switchDatabase = () => {
      // Chat history automatically switches via computed property
      scrollToBottom()
    }

    const scrollToBottom = () => {
      nextTick(() => {
        if (chatContainer.value) {
          chatContainer.value.scrollTop = chatContainer.value.scrollHeight
        }
      })
    }

    const sendMessage = async () => {
      if (!inputMessage.value.trim() || loading.value || !activeSessionId.value) return

      const userMessage = {
        text: inputMessage.value,
        sender: 'user',
        timestamp: new Date().toISOString()
      }

      // Add to current session's chat history
      if (!chatHistories.value[activeSessionId.value]) {
        chatHistories.value[activeSessionId.value] = []
      }
      chatHistories.value[activeSessionId.value].push(userMessage)
      scrollToBottom()

      const message = inputMessage.value
      inputMessage.value = ''
      loading.value = true

      try {
        const response = await api.sendChatMessage(message, activeSessionId.value)

        const botMessage = {
          text: response.response || 'Query executed successfully.',
          sender: 'bot',
          timestamp: new Date().toISOString(),
          chartData: response.chart_data || null,
          tableData: response.table_data || null
        }

        chatHistories.value[activeSessionId.value].push(botMessage)
        saveConnectionsToStorage()
        scrollToBottom()

      } catch (error) {
        const errorMsg = {
          text: error.response?.data?.detail || 'An error occurred. Please ensure backend is running.',
          sender: 'bot',
          timestamp: new Date().toISOString()
        }
        chatHistories.value[activeSessionId.value].push(errorMsg)
        scrollToBottom()
      } finally {
        loading.value = false
      }
    }

    const clearChat = () => {
      if (!activeSessionId.value) return
      
      if (confirm('Clear all chat history for this database?')) {
        chatHistories.value[activeSessionId.value] = []
        saveConnectionsToStorage()
      }
    }

    const saveConnectionsToStorage = () => {
      localStorage.setItem('connections', JSON.stringify(connections.value))
      localStorage.setItem('chatHistories', JSON.stringify(chatHistories.value))
      localStorage.setItem('activeSessionId', activeSessionId.value)
    }

    const loadConnectionsFromStorage = () => {
      const savedConnections = localStorage.getItem('connections')
      const savedHistories = localStorage.getItem('chatHistories')
      const savedActiveSession = localStorage.getItem('activeSessionId')

      if (savedConnections) {
        connections.value = JSON.parse(savedConnections)
      }
      if (savedHistories) {
        chatHistories.value = JSON.parse(savedHistories)
      }
      if (savedActiveSession && connections.value.some(c => c.sessionId === savedActiveSession)) {
        activeSessionId.value = savedActiveSession
      } else if (connections.value.length > 0) {
        activeSessionId.value = connections.value[0].sessionId
      }
    }

    onMounted(() => {
      loadConnectionsFromStorage()
      scrollToBottom()

      // Handle responsive panel toggle
      const handleResize = () => {
        if (window.innerWidth >= 768) {
          showRightPanel.value = true
        }
      }
      window.addEventListener('resize', handleResize)
    })

    return {
      showRightPanel,
      connections,
      activeSessionId,
      inputMessage,
      loading,
      chatContainer,
      form,
      showPassword,
      connectLoading,
      connectionTested,
      successMessage,
      errorMessage,
      showAddForm,
      exampleQueries,
      messages,
      updateDefaultPort,
      testConnection,
      handleConnect,
      disconnectDatabase,
      reconnectDatabase,
      switchDatabase,
      sendMessage,
      clearChat
    }
  }
}
</script>

<style scoped>
.workspace {
  display: flex;
  height: calc(100vh - 140px);
  gap: 0;
  overflow: hidden;
}

.left-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  padding: 1rem;
  overflow: hidden;
}

.right-panel {
  width: 400px;
  background: #f8f9fa;
  border-left: 2px solid #dee2e6;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: transform 0.3s ease;
}

.panel-header {
  padding: 1rem;
  border-bottom: 1px solid #dee2e6;
  background: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.chat-card {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.chat-card .card-body {
  display: flex;
  flex-direction: column;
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
}

.connection-item {
  padding: 0.75rem;
  border: 1px solid #dee2e6;
  border-radius: 0.5rem;
  margin-bottom: 0.5rem;
  background: white;
  transition: all 0.2s;
}

.connection-item:hover {
  border-color: #0d6efd;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.connection-item.active {
  border-color: #0d6efd;
  background: #e7f1ff;
}

/* Accordion transition */
.card-body {
  transition: all 0.3s ease;
}

.card-header {
  user-select: none;
}

.card-header:hover {
  background-color: #e9ecef !important;
}

/* Scrollbar styling */
.chat-messages::-webkit-scrollbar,
.panel-body::-webkit-scrollbar {
  width: 8px;
}

.chat-messages::-webkit-scrollbar-track,
.panel-body::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 10px;
}

.chat-messages::-webkit-scrollbar-thumb,
.panel-body::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 10px;
}

.chat-messages::-webkit-scrollbar-thumb:hover,
.panel-body::-webkit-scrollbar-thumb:hover {
  background: #555;
}

/* Mobile Responsive */
@media (max-width: 767px) {
  .workspace {
    position: relative;
  }

  .right-panel {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    width: 100%;
    max-width: 400px;
    z-index: 1000;
    transform: translateX(100%);
    box-shadow: -2px 0 10px rgba(0,0,0,0.1);
  }

  .right-panel.show {
    transform: translateX(0);
  }
}
</style>
