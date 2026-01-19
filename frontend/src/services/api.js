import axios from 'axios'

// Get API URL from environment variable
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Create axios instance
const apiClient = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json'
  },
  timeout: 30000 // 30 seconds
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add any auth tokens here if needed
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    // Handle errors globally
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data)
    } else if (error.request) {
      // Request was made but no response
      console.error('Network Error:', error.request)
    } else {
      // Something else happened
      console.error('Error:', error.message)
    }
    return Promise.reject(error)
  }
)

// API Methods
export default {
  // Test database connection
  async testConnection(config) {
    try {
      const response = await apiClient.post('/database/test-connection', config)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Connect and save to Redis (returns session_id)
  async connectDatabase(config) {
    try {
      const response = await apiClient.post('/database/connect', config)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Disconnect and remove from Redis
  async disconnectDatabase(sessionId) {
    try {
      const response = await apiClient.delete(`/database/disconnect/${sessionId}`)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Get list of tables from database using session_id
  async getTables(sessionId) {
    try {
      const response = await apiClient.get(`/database/get-tables/${sessionId}`)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Get schema for a specific table using session_id
  async getSchema(sessionId, tableName) {
    try {
      const response = await apiClient.get(`/database/get-schema/${sessionId}/${tableName}`)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // Send chat message with session_id
  async sendChatMessage(message, sessionId) {
    try {
      const response = await apiClient.post('/chat/message', {
        message: message,
        session_id: sessionId
      })
      return response.data
    } catch (error) {
      throw error
    }
  }
}
