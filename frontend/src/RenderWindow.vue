<template>
  <div class="render-window">
    <div class="render-container" ref="renderContainer">
      <WechatChatRenderer :chat-data="chatData" ref="chatRenderer" />
    </div>
  </div>
</template>

<script>
import { useChatStore } from './stores/chatStore'
import { storeToRefs } from 'pinia'
import WechatChatRenderer from './components/WechatChatRenderer.vue'

export default {
  name: 'RenderWindow',
  components: {
    WechatChatRenderer
  },
  setup() {
    const store = useChatStore()
    const { chatData } = storeToRefs(store)
    return {
      chatData,
      store
    }
  },
  mounted() {
    // 监听配置窗口的数据变化
    this.setupDataSync()
  },
  beforeUnmount() {
    // 清理事件监听器，防止内存泄漏
    window.removeEventListener('storage', this.storageHandler)
  },
  methods: {
    storageHandler(e) {
      if (e.key === 'chatData') {
        try {
          this.store.chatData = JSON.parse(e.newValue)
        } catch (err) {
          console.error('同步数据失败:', err)
        }
      }
    },
    setupDataSync() {
      // localStorage 同步（Web 版）
      window.addEventListener('storage', this.storageHandler)

      // 初始加载
      this.loadChatData()
    },

    async loadChatData() {
      // 从 localStorage 加载数据
      const saved = localStorage.getItem('chatData')
      if (saved) {
        try {
          this.store.chatData = JSON.parse(saved)
        } catch (err) {
          console.error('加载数据失败:', err)
        }
      }
    }
  }
}
</script>

<style>
/* 渲染窗口专用样式 - 无边框、简洁 */
.render-window {
  width: 100vw;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: rgb(243, 243, 243);
  overflow: hidden;
}

.render-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow: auto;
}

/* Electron 无边框模式下的特殊样式 */
:root[data-electron='true'] .render-window {
  background: transparent;
}
</style>
