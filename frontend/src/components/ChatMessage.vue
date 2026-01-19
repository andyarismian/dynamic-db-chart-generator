<template>
  <div class="chat-message" :class="messageClass">
    <div class="message-bubble">
      <div class="message-header">
        <strong>{{ message.sender === 'user' ? 'Anda' : 'Bot' }}</strong>
        <small class="text-muted ms-2">{{ formattedTime }}</small>
      </div>
      <div class="message-text">{{ message.text }}</div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'ChatMessage',
  props: {
    message: {
      type: Object,
      required: true,
      validator: (value) => {
        return value.text && value.sender && value.timestamp
      }
    }
  },
  setup(props) {
    const messageClass = computed(() => {
      return props.message.sender === 'user' ? 'message-user' : 'message-bot'
    })

    const formattedTime = computed(() => {
      const date = new Date(props.message.timestamp)
      return date.toLocaleTimeString('id-ID', { 
        hour: '2-digit', 
        minute: '2-digit' 
      })
    })

    return {
      messageClass,
      formattedTime
    }
  }
}
</script>

<style scoped>
.chat-message {
  margin-bottom: 1rem;
  display: flex;
}

.message-user {
  justify-content: flex-end;
}

.message-bot {
  justify-content: flex-start;
}

.message-bubble {
  max-width: 70%;
  padding: 0.75rem 1rem;
  border-radius: 1rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.message-user .message-bubble {
  background-color: #0d6efd;
  color: white;
  border-bottom-right-radius: 0.25rem;
}

.message-bot .message-bubble {
  background-color: #f8f9fa;
  color: #212529;
  border-bottom-left-radius: 0.25rem;
}

.message-header {
  margin-bottom: 0.25rem;
  font-size: 0.875rem;
}

.message-user .message-header {
  color: rgba(255, 255, 255, 0.9);
}

.message-text {
  word-wrap: break-word;
  white-space: pre-wrap;
}
</style>
