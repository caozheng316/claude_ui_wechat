<template>
  <div id="config-window">
    <!-- 主内容区：预览区 + 右侧 3 面板 -->
    <main class="app-main">

      <!-- 1. 预览区（左侧，包含编辑功能和底部操作栏） -->
      <aside class="panel preview-panel">
        <h2 class="panel-title">📱 预览区</h2>
        <div class="panel-content">
          <div class="preview-container">
            <WechatChatRenderer
              :chat-data="chatData"
              ref="chatRenderer"
              @add-message="addMessage"
              @edit-message="editMessage"
              @delete-message="deleteMessage"
            />
          </div>
        </div>
        <!-- 底部操作栏 -->
        <div class="preview-footer">
          <!-- 第一行：操作按钮 -->
          <div class="footer-top">
            <button @click="refreshPreview" class="btn-secondary btn-sm">🔄 刷新</button>
            <button @click="exportImage" class="btn-primary btn-sm">📷 导出</button>
            <button @click="resetChat" class="btn-secondary btn-sm">🗑️ 重置</button>
            <button @click="openRenderWindow" class="btn-link btn-sm">🖼️ 新窗口</button>
          </div>

          <!-- 第二行：保存 + 聊天记录选择 -->
          <div class="footer-bottom">
            <button @click="saveChat" class="btn-success">💾 保存</button>
            <div class="footer-center">
              <select v-model="selectedChatFile" @change="loadSelectedChat" class="chat-select">
                <option value="">选择聊天记录...</option>
                <option v-for="chat in chatList" :key="chat.filename" :value="chat.filename">
                  {{ chat.filename }}
                </option>
              </select>
              <button @click="refreshChatList" class="btn-icon" title="刷新">🔄</button>
            </div>
          </div>
        </div>
      </aside>

      <!-- 右侧 2 个面板容器 -->
      <div class="right-panels">
        <!-- 2. 人物库 -->
        <aside class="panel character-panel">
          <h2 class="panel-title">👥 人物库</h2>
          <div class="panel-content" style="padding: 0; display: flex; flex-direction: column;">
            <CharacterLibrary />
          </div>
        </aside>

        <!-- 3. 外观设置区 -->
        <aside class="panel appearance-panel">
          <h2 class="panel-title">🎨 外观设置</h2>
          <div class="panel-content">
            <AppearanceSettingsPanel />
          </div>
        </aside>
      </div>

    </main>
  </div>
</template>

<script>
import { useChatStore } from './stores/chatStore'
import { storeToRefs } from 'pinia'
import html2canvas from 'html2canvas'
import WechatChatRenderer from './components/WechatChatRenderer.vue'
import CharacterLibrary from './components/CharacterLibrary.vue'
import AppearanceSettingsPanel from './components/AppearanceSettingsPanel.vue'

export default {
  name: 'ConfigWindow',
  components: {
    WechatChatRenderer,
    CharacterLibrary,
    AppearanceSettingsPanel
  },
  setup() {
    const store = useChatStore()
    const { chatData, avatars, emoticons, chatList, selectedChatFile } = storeToRefs(store)
    return {
      chatData,
      avatars,
      emoticons,
      chatList,
      selectedChatFile,
      store
    }
  },
  mounted() {
    this.loadAvatars()
    this.loadEmoticons()
    this.loadChatList()
    this.setupDataSync()
  },
  methods: {
    setupDataSync() {
      this.$watch('chatData', (newData) => {
        localStorage.setItem('chatData', JSON.stringify(newData))
      }, { deep: true })
    },

    async loadAvatars() {
      await this.store.loadAvatars()
    },
    async loadEmoticons() {
      await this.store.loadEmoticons()
    },
    async loadChatList() {
      await this.store.loadChatList()
    },

    async saveChat() {
      const success = await this.store.saveChat()
      if (success) alert('聊天记录已保存')
      else alert('保存失败')
    },
    async loadSelectedChat() {
      if (!this.selectedChatFile) return
      try {
        await this.store.loadChat(this.selectedChatFile)
      } catch (e) {
        alert('加载失败：' + e.message)
      }
    },
    refreshChatList() {
      this.loadChatList()
      alert('已刷新')
    },
    resetChat() {
      if (confirm('确定要重置所有数据吗？')) {
        this.store.resetChatData()
      }
    },

    refreshPreview() {
      const container = this.$refs.chatRenderer?.$el
      if (container) {
        container.style.opacity = '0.5'
        setTimeout(() => {
          container.style.opacity = '1'
        }, 100)
      }
    },
    async exportImage() {
      try {
        const element = this.$refs.chatRenderer.$el
        const canvas = await html2canvas(element, {
          useCORS: true,
          backgroundColor: '#f5f5f5',
          width: element.scrollWidth,
          height: element.scrollHeight
        })

        const imageData = canvas.toDataURL('image/jpeg', 0.95)
        const filename = `export_${Date.now()}.jpg`

        await this.store.exportImage(imageData, filename)

        const link = document.createElement('a')
        link.download = filename
        link.href = imageData
        link.click()

        alert('导出成功！')
      } catch (e) {
        console.error('导出失败:', e)
        alert('导出失败：' + e.message)
      }
    },
    openRenderWindow() {
      window.open('/render', '_blank', 'width=450,height=800')
    },

    // 消息编辑方法（通过事件调用 store）
    addMessage(content, userId) {
      this.store.addMessageText(content, userId)
    },
    editMessage(index, content) {
      this.store.updateMessage(index, { content })
    },
    deleteMessage(index) {
      this.store.removeMessage(index)
    }
  }
}
</script>

<style>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #f5f5f5;
}

#config-window {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #fff;
}

/* 主内容区：预览区 + 3 面板 */
.app-main {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* 预览区 - 左侧，占据所有剩余空间（包含底部操作栏） */
.preview-panel {
  flex: 1;
  min-width: 400px;
  background: #ffffff;
  border-right: 2px solid #d0d0d0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 预览区底部操作栏 */
.preview-footer {
  background: white;
  border-top: 2px solid #07c160;
  padding: 12px;
  flex-shrink: 0;
}

.panel-title {
  font-size: 14px;
  font-weight: bold;
  color: #ffffff;
  padding: 12px;
  background: #07c160;
  border-bottom: 2px solid #bbf7d0;
  flex-shrink: 0;
}

.panel-content {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.preview-container {
  background: rgb(243, 243, 243);
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 12px;
  padding: 20px;
  display: flex;
  justify-content: center;
}

/* 右侧 2 个面板容器 - 固定总宽度 */
.right-panels {
  display: flex;
  flex-shrink: 0;
  width: 560px; /* 300+260 */
}

.panel {
  display: flex;
  flex-direction: column;
  border-right: 1px solid #e0e0e0;
  overflow: hidden;
  flex-shrink: 0;
}

.panel:last-child {
  border-right: none;
}

/* 人物库 */
.character-panel {
  width: 300px;
}

/* 外观设置区 */
.appearance-panel {
  width: 260px;
  background: #f9f9f9;
}

/* 预览区底部操作栏 */
.preview-footer {
  background: white;
  border-top: 2px solid #07c160;
  padding: 12px;
  flex-shrink: 0;
}

.footer-top {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.footer-bottom {
  display: flex;
  gap: 16px;
  align-items: center;
}

.footer-center {
  display: flex;
  gap: 8px;
  align-items: center;
  flex: 1;
}

.chat-select {
  flex: 1;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  background: #fff;
  cursor: pointer;
  max-width: 300px;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.btn-link {
  background: #07c160;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-link:hover {
  background: #059669;
}

/* 按钮样式 */
.btn-primary,
.btn-secondary,
.btn-success {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
}

.btn-primary {
  background: #07c160;
  color: white;
}

.btn-primary:hover {
  background: #06ad56;
}

.btn-secondary {
  background: #e0e0e0;
  color: #333;
}

.btn-secondary:hover {
  background: #d0d0d0;
}

.btn-success {
  background: #07c160;
  color: white;
  padding: 10px 24px;
  font-weight: bold;
}

.btn-success:hover {
  background: #06ad56;
}

/* 滚动条样式 */
.panel-content::-webkit-scrollbar {
  width: 6px;
}

.panel-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.panel-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.panel-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
