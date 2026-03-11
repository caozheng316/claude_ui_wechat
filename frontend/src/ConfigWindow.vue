<template>
  <div id="config-window">
    <!-- 主内容区：预览区 + 右侧 3 面板 -->
    <main class="app-main">

      <!-- 1. 预览区（左侧） -->
      <aside class="panel preview-panel">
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
      </aside>

      <!-- 右侧面板容器 -->
      <div class="right-panels">
        <!-- 人物库 -->
        <aside class="panel character-panel">
          <div class="panel-content" style="padding: 0; display: flex; flex-direction: column;">
            <CharacterLibrary ref="characterLibrary" />
          </div>
        </aside>

        <!-- 设置面板 -->
        <aside class="panel settings-panel">
          <div class="panel-content">
            <!-- 人物库操作 -->
            <div class="setting-section">
              <h3 class="setting-title">👥 人物库操作</h3>
              <div class="button-grid">
                <button @click="$refs.characterLibrary?.refreshLibrary()" class="btn-secondary btn-sm">🔄 刷新</button>
                <button @click="$refs.characterLibrary?.addCharacter()" class="btn-secondary btn-sm">➕ 添加人物</button>
                <button @click="$refs.characterLibrary?.addTimeNotice()" class="btn-secondary btn-sm">🕐 添加时间</button>
              </div>
            </div>

            <!-- 分割线 -->
            <div class="setting-divider"></div>

            <!-- 界面风格 -->
            <div class="setting-section">
              <h3 class="setting-title">📱 界面风格</h3>
              <select v-model="chatData.style" class="setting-select">
                <option value="android">🤖 Android</option>
                <option value="windows">💻 Windows</option>
              </select>
            </div>

            <!-- 聊天类型 -->
            <div class="setting-section">
              <h3 class="setting-title">💬 聊天类型</h3>
              <select v-model="chatData.chatType" class="setting-select">
                <option value="private">💬 私聊</option>
                <option value="group">👥 群聊</option>
              </select>
            </div>

            <!-- 分割线 -->
            <div class="setting-divider"></div>

            <!-- 快捷操作 -->
            <div class="setting-section">
              <h3 class="setting-title">⚡ 快捷操作</h3>
              <div class="button-grid">
                <button @click="refreshPreview" class="btn-secondary btn-sm">🔄 刷新</button>
                <button @click="openRenderWindow" class="btn-secondary btn-sm">🖼️ 新窗口</button>
                <button @click="resetChat" class="btn-secondary btn-sm">🗑️ 重置</button>
              </div>
            </div>

            <!-- 分割线 -->
            <div class="setting-divider"></div>

            <!-- 数据管理 -->
            <div class="setting-section">
              <h3 class="setting-title">💾 数据管理</h3>
              <!-- 聊天记录选择器 -->
              <div class="chat-file-select">
                <select v-model="selectedChatFile" @change="loadSelectedChat" class="setting-select chat-select-custom">
                  <option value="">选择聊天记录...</option>
                  <option v-for="chat in chatListWithDisplay" :key="chat.filename" :value="chat.filename">
                    {{ chat.displayName }}
                  </option>
                </select>
                <button @click="refreshChatList" class="btn-icon" title="刷新">🔄</button>
              </div>
              <!-- 操作按钮 -->
              <div class="button-group chat-actions">
                <button @click="renameCurrentFile" class="btn-secondary btn-block" :disabled="!selectedChatFile">✏️ 重命名</button>
                <button @click="deleteCurrentFile" class="btn-secondary btn-block" :disabled="!selectedChatFile">🗑️ 删除</button>
              </div>
              <div class="button-group">
                <button @click="saveChatWithDialog" class="btn-success btn-block">💾 保存</button>
                <button @click="exportImage" class="btn-primary btn-block">📷 导出</button>
              </div>
            </div>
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

export default {
  name: 'ConfigWindow',
  components: {
    WechatChatRenderer,
    CharacterLibrary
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
  computed: {
    // 生成带显示名称的聊天列表
    chatListWithDisplay() {
      return (this.chatList || []).map(chat => {
        const info = this.parseChatFilename(chat.filename)
        return {
          ...chat,
          displayName: `${info.me} vs ${info.other} - ${info.date}`
        }
      })
    }
  },
  mounted() {
    this.loadAvatars()
    this.loadEmoticons()
    this.loadChatList()
    this.setupDataSync()
  },
  methods: {
    // 解析聊天文件名，提取"我"、"对方"、日期
    parseChatFilename(filename) {
      // 格式：{我} vs {对方} - {日期}.json
      const match = filename.match(/^(.+?) vs (.+?) - (\d{8})\.json$/)
      if (match) {
        return { me: match[1], other: match[2], date: match[3] }
      }
      return { me: '未知', other: '未知', date: '未知' }
    },

    // 获取"我"的昵称（从人物库第一个选中的人物）
    getMeNickname() {
      // 从人物库选中的角色列表取第一个
      const characters = this.store.characters
      const selectedIds = this.store.selectedCharIds
      if (selectedIds.length > 0) {
        const char = characters.find(c => c.id === selectedIds[0])
        if (char) return char.nickname
      }
      // 如果没有选中人物，从聊天消息中推断
      if (this.chatData.messages.length > 0) {
        // 找到第一个非 notice 类型的消息
        const firstMsg = this.chatData.messages.find(m => m.type !== 'notice')
        if (firstMsg && firstMsg.userId) {
          const user = this.chatData.users.find(u => u.id === firstMsg.userId)
          if (user) return user.name
        }
      }
      return '我'
    },

    // 获取"对方"的昵称
    getOtherNickname() {
      const meNickname = this.getMeNickname()
      // 找到除"我"之外的第一个用户
      const otherUser = this.chatData.users.find(u => u.name !== meNickname)
      if (otherUser) return otherUser.name

      // 如果是群聊或没有其他人，返回"群聊"
      if (this.chatData.chatType === 'group') {
        return '群聊'
      }

      // 从消息中找发送者
      const firstMsg = this.chatData.messages.find(m => {
        if (m.type === 'notice') return false
        const user = this.chatData.users.find(u => u.id === m.userId)
        return user && user.name !== meNickname
      })
      if (firstMsg) {
        const user = this.chatData.users.find(u => u.id === firstMsg.userId)
        if (user) return user.name
      }

      return '对方'
    },

    // 生成保存文件名
    generateSaveFilename() {
      const me = this.getMeNickname()
      const other = this.getOtherNickname()
      const date = new Date().toISOString().slice(0, 10).replace(/-/g, '')
      return `${me} vs ${other} - ${date}.json`
    },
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

    async saveChatWithDialog() {
      const defaultName = this.generateSaveFilename()

      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 400px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">💾 保存聊天记录</h3>
            <div style="margin-bottom: 16px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">文件名：</label>
              <input id="save-filename-input" type="text" value="${defaultName}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
              <p style="font-size: 12px; color: #999; margin-top: 4px;">格式：{我} vs {对方} - {日期}.json</p>
            </div>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="save-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="save-confirm" style="padding: 8px 16px; border: none; background: #07c160; color: white; border-radius: 4px; cursor: pointer;">保存</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#save-cancel')
      const confirmBtn = dialog.querySelector('#save-confirm')
      const input = dialog.querySelector('#save-filename-input')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      confirmBtn.onclick = async () => {
        const filename = input.value.trim()
        if (!filename) {
          alert('文件名不能为空')
          return
        }
        if (!filename.endsWith('.json')) {
          alert('文件名必须以 .json 结尾')
          return
        }

        // 保存时使用用户输入的文件名
        const res = await fetch('/api/chats?filename=' + encodeURIComponent(filename), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(this.chatData)
        })

        if (res.ok) {
          await this.loadChatList()
          this.selectedChatFile = filename
          alert('保存成功！')
        } else {
          const error = await res.json()
          alert('保存失败：' + (error.detail || '未知错误'))
        }
        cleanup()
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') cleanup()
        if (e.key === 'Enter') confirmBtn.click()
      }

      input.focus()
      input.select()
    },

    async renameCurrentFile() {
      if (!this.selectedChatFile) {
        alert('请先选择一个聊天记录')
        return
      }

      const oldFilename = this.selectedChatFile
      const parsed = this.parseChatFilename(oldFilename)

      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 400px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">✏️ 重命名</h3>
            <div style="margin-bottom: 16px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">新文件名：</label>
              <input id="rename-filename-input" type="text" value="${oldFilename}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
            </div>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="rename-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="rename-confirm" style="padding: 8px 16px; border: none; background: #07c160; color: white; border-radius: 4px; cursor: pointer;">确定</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#rename-cancel')
      const confirmBtn = dialog.querySelector('#rename-confirm')
      const input = dialog.querySelector('#rename-filename-input')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      confirmBtn.onclick = async () => {
        const newFilename = input.value.trim()
        if (!newFilename) {
          alert('文件名不能为空')
          return
        }
        if (!newFilename.endsWith('.json')) {
          alert('文件名必须以 .json 结尾')
          return
        }
        if (newFilename === oldFilename) {
          cleanup()
          return
        }

        try {
          const res = await fetch(`/api/chats/${encodeURIComponent(oldFilename)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ newFilename })
          })

          if (res.ok) {
            await this.loadChatList()
            this.selectedChatFile = newFilename
            alert('重命名成功！')
          } else {
            const error = await res.json()
            alert('重命名失败：' + (error.detail || '未知错误'))
          }
        } catch (e) {
          alert('重命名失败：' + e.message)
        }
        cleanup()
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') cleanup()
        if (e.key === 'Enter') confirmBtn.click()
      }

      input.focus()
      input.select()
    },

    async deleteCurrentFile() {
      if (!this.selectedChatFile) {
        alert('请先选择一个聊天记录')
        return
      }

      const filename = this.selectedChatFile
      const parsed = this.parseChatFilename(filename)

      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 350px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">确认删除</h3>
            <p style="margin: 0 0 20px 0; color: #666; font-size: 14px;">确定要删除 "${parsed.me} vs ${parsed.other} - ${parsed.date}" 吗？此操作不可恢复。</p>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="delete-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="delete-confirm" style="padding: 8px 16px; border: none; background: #ef4444; color: white; border-radius: 4px; cursor: pointer;">删除</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#delete-cancel')
      const confirmBtn = dialog.querySelector('#delete-confirm')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      confirmBtn.onclick = async () => {
        try {
          const res = await this.store.deleteChat(filename)
          if (res) {
            this.selectedChatFile = ''
            alert('删除成功！')
          } else {
            alert('删除失败')
          }
        } catch (e) {
          alert('删除失败：' + e.message)
        }
        cleanup()
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') cleanup()
      }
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

        // 根据模式设置导出尺寸（放大 3 倍）
        const isAndroid = this.chatData.style === 'android'
        const baseWidth = 375
        const baseHeight = 812
        const scale = 3

        const canvas = await html2canvas(element, {
          useCORS: true,
          backgroundColor: '#f5f5f5',
          width: baseWidth * scale,
          height: baseHeight * scale,
          scale: scale,
          windowWidth: baseWidth * scale,
          windowHeight: baseHeight * scale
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

/* 右侧面板容器 - 固定总宽度 600px (300+300) */
.right-panels {
  display: flex;
  flex-shrink: 0;
  width: 600px;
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
  border-right: 1px solid #e0e0e0;
}

/* 设置面板 */
.settings-panel {
  width: 300px;
  background: #f9f9f9;
}

/* 设置区域样式 */
.setting-section {
  margin-bottom: 16px;
}

.setting-title {
  font-size: 13px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
  padding: 0;
}

.setting-select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  background: #fff;
  cursor: pointer;
  outline: none;
  transition: border-color 0.2s;
}

.setting-select:hover {
  border-color: #07c160;
}

.setting-select:focus {
  border-color: #07c160;
}

.setting-divider {
  height: 1px;
  background: #e0e0e0;
  margin: 16px 0;
}

.chat-file-select {
  display: flex;
  gap: 8px;
}

.chat-file-select .setting-select {
  flex: 1;
}

/* 聊天操作按钮组 */
.chat-actions {
  margin-top: 8px;
}

.chat-actions .btn-secondary {
  background: #e0e0e0;
  color: #333;
}

.chat-actions .btn-secondary:hover:not(:disabled) {
  background: #d0d0d0;
}

.chat-actions .btn-secondary:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* 自定义下拉菜单样式 */
.chat-select-custom {
  font-size: 12px;
}

.button-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.button-group {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.btn-block {
  flex: 1;
  padding: 10px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-success {
  background: #07c160;
  color: white;
}

.btn-success:hover {
  background: #06ad56;
}

.btn-primary {
  background: #07c160;
  color: white;
}

.btn-primary:hover {
  background: #06ad56;
}

/* 底部提示 */
.hint-text {
  font-size: 12px;
  color: #999;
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
