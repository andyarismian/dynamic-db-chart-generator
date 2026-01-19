import { defineStore } from 'pinia'

export const useDatabaseStore = defineStore('database', {
  state: () => ({
    databaseConfig: null,
    sessionId: null,
    isConnected: false,
    chatHistory: []
  }),

  actions: {
    setDatabaseConfig(config) {
      this.databaseConfig = config
      // Save to localStorage for persistence
      localStorage.setItem('databaseConfig', JSON.stringify(config))
    },

    setSessionId(sessionId) {
      this.sessionId = sessionId
      localStorage.setItem('sessionId', sessionId)
    },

    setConnected(status) {
      this.isConnected = status
      localStorage.setItem('isConnected', JSON.stringify(status))
    },

    addChatMessage(message) {
      this.chatHistory.push({
        ...message,
        timestamp: new Date().toISOString()
      })
      // Limit history to last 100 messages
      if (this.chatHistory.length > 100) {
        this.chatHistory = this.chatHistory.slice(-100)
      }
      localStorage.setItem('chatHistory', JSON.stringify(this.chatHistory))
    },

    clearChat() {
      this.chatHistory = []
      localStorage.removeItem('chatHistory')
    },

    disconnect() {
      this.databaseConfig = null
      this.sessionId = null
      this.isConnected = false
      this.chatHistory = []
      localStorage.removeItem('databaseConfig')
      localStorage.removeItem('sessionId')
      localStorage.removeItem('isConnected')
      localStorage.removeItem('chatHistory')
    },

    // Load from localStorage on app start
    loadFromStorage() {
      const config = localStorage.getItem('databaseConfig')
      const sessionId = localStorage.getItem('sessionId')
      const connected = localStorage.getItem('isConnected')
      const history = localStorage.getItem('chatHistory')

      if (config) {
        this.databaseConfig = JSON.parse(config)
      }
      if (sessionId) {
        this.sessionId = sessionId
      }
      if (connected) {
        this.isConnected = JSON.parse(connected)
      }
      if (history) {
        this.chatHistory = JSON.parse(history)
      }
    }
  },

  getters: {
    getDatabaseConfig: (state) => state.databaseConfig,
    getSessionId: (state) => state.sessionId,
    getIsConnected: (state) => state.isConnected,
    getChatHistory: (state) => state.chatHistory
  }
})
