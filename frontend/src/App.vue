<template>
  <div id="app">
    <nav class="navbar navbar-dark bg-primary">
      <div class="container-fluid">
        <span class="navbar-brand mb-0 h1">
          <i class="bi bi-database-fill"></i>
          Database to Chart - Multi Connection Workspace
        </span>
        <span class="navbar-text text-white" v-if="activeConnections > 0">
          <i class="bi bi-circle-fill text-success"></i>
          {{ activeConnections }} Active Connection{{ activeConnections > 1 ? 's' : '' }}
        </span>
      </div>
    </nav>

    <router-view />
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'App',
  setup() {
    const activeConnections = ref(0)

    const updateConnectionCount = () => {
      const connections = localStorage.getItem('connections')
      if (connections) {
        activeConnections.value = JSON.parse(connections).length
      } else {
        activeConnections.value = 0
      }
    }

    onMounted(() => {
      updateConnectionCount()
      
      // Listen for storage changes
      window.addEventListener('storage', updateConnectionCount)
      
      // Poll for updates every 2 seconds
      setInterval(updateConnectionCount, 2000)
    })

    return {
      activeConnections
    }
  }
}
</script>

<style>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

body {
  margin: 0;
  overflow: hidden;
}

/* Bootstrap Icons */
@import url('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css');
</style>
