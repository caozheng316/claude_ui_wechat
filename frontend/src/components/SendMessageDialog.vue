<template>
  <div class="send-message-dialog" @click.self="close">
    <div class="dialog-content">
      <h3 class="dialog-title">发送消息 - {{ character.nickname }}</h3>

      <!-- 消息类型标签（底部） -->
      <div class="message-types">
        <span
          v-for="type in messageTypesList"
          :key="type.key"
          class="type-tag"
          :class="{
            'active': selectedType === type.key,
            'disabled': !type.enabled
          }"
          @click="selectType(type.key)"
        >
          {{ type.icon }} {{ type.label }}
        </span>
      </div>

      <!-- 文字消息编辑区 -->
      <div class="editor-area">
        <textarea
          v-if="selectedType === 'text'"
          v-model="textContent"
          placeholder="请输入消息内容..."
          rows="6"
          autofocus
        ></textarea>

        <!-- 其他类型占位（预留） -->
        <div v-else class="placeholder-hint">
          {{ messageTypesList.find(t => t.key === selectedType)?.label }}消息类型开发中...
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="dialog-actions">
        <button @click="close" class="btn-cancel">取消</button>
        <button @click="send" class="btn-send" :disabled="!canSend">发送</button>
      </div>
    </div>
  </div>
</template>

<script>
import { messageTypes, createMessage } from '../messageTypes'

export default {
  name: 'SendMessageDialog',
  props: {
    character: {
      type: Object,
      required: true
    },
    users: {
      type: Array,
      required: true
    }
  },
  emits: ['send', 'close'],
  setup() {
    return {
      messageTypesList: Object.values(messageTypes)
    }
  },
  data() {
    return {
      selectedType: 'text',
      textContent: ''
    }
  },
  computed: {
    canSend() {
      if (this.selectedType === 'text') {
        return this.textContent.trim().length > 0
      }
      return false
    }
  },
  methods: {
    selectType(typeKey) {
      const type = messageTypes[typeKey]
      if (!type.enabled) return
      this.selectedType = typeKey
    },

    send() {
      if (!this.canSend) return

      // 查找或创建用户
      let user = this.users.find(u => u.name === this.character.nickname)
      if (!user) {
        const newUserId = this.users.length > 0
          ? Math.max(...this.users.map(u => u.id)) + 1
          : 1
        user = {
          id: newUserId,
          name: this.character.nickname,
          avatar: this.character.char_path
        }
      }

      // 创建消息
      const message = createMessage(this.selectedType, user.id, {
        content: this.textContent.trim()
      })

      this.$emit('send', message, user)
      this.close()
    },

    close() {
      this.$emit('close')
    }
  }
}
</script>

<style scoped>
.send-message-dialog {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
}

.dialog-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  width: 450px;
  max-width: 90vw;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.dialog-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
}

.message-types {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 0;
  border-top: 1px solid #eee;
  border-bottom: 1px solid #eee;
  margin-bottom: 16px;
}

.type-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  background: #f5f5f5;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.type-tag:hover {
  background: #e8e8e8;
}

.type-tag.active {
  background: #e8f5e9;
  border-color: #07c160;
  color: #07c160;
}

.type-tag.disabled {
  opacity: 0.4;
  cursor: not-allowed;
  filter: grayscale(100%);
}

.type-tag.disabled:hover {
  background: #f5f5f5;
}

.editor-area {
  min-height: 150px;
}

.editor-area textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
  outline: none;
  transition: border-color 0.2s;
}

.editor-area textarea:focus {
  border-color: #07c160;
}

.placeholder-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 150px;
  color: #999;
  font-size: 14px;
  background: #f9f9f9;
  border-radius: 8px;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}

.btn-cancel,
.btn-send {
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel {
  background: white;
  border: 1px solid #ddd;
  color: #333;
}

.btn-cancel:hover {
  background: #f5f5f5;
}

.btn-send {
  background: #07c160;
  border: none;
  color: white;
}

.btn-send:hover:not(:disabled) {
  background: #06ad56;
}

.btn-send:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
