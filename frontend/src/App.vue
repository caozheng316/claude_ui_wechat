<template>
  <div id="app">
    <main class="app-main">
      <!-- 左侧设置面板 -->
      <aside class="settings-panel">
        <h2>设置</h2>

        <!-- 外观设置 -->
        <section class="setting-section">
          <h3>外观设置</h3>
          <div class="form-group">
            <label>界面风格</label>
            <select v-model="chatData.style">
              <option value="android">Android</option>
              <option value="windows">Windows</option>
            </select>
          </div>
          <div class="form-group">
            <label>聊天标题</label>
            <input type="text" v-model="chatData.title" />
          </div>
          <div class="form-group">
            <label>聊天类型</label>
            <select v-model="chatData.chatType">
              <option value="private">私聊</option>
              <option value="group">群聊</option>
            </select>
          </div>

          <!-- 状态栏设置 -->
          <div class="form-group">
            <label>手机时间</label>
            <input type="text" v-model="chatData.appearance.phoneTime" placeholder="14:25" />
          </div>
          <div class="form-group">
            <label>信号强度 (1-4)</label>
            <input type="number" v-model.number="chatData.appearance.signal" min="1" max="4" />
          </div>
          <div class="form-group">
            <label>网络类型</label>
            <select v-model="chatData.appearance.networkType">
              <option value="WiFi">WiFi</option>
              <option value="5G">5G</option>
              <option value="4G">4G</option>
              <option value="3G">3G</option>
            </select>
          </div>
          <div class="form-group">
            <label>电量 (0-100)</label>
            <input type="range" v-model.number="chatData.appearance.battery" min="0" max="100" />
            <span>{{ chatData.appearance.battery }}%</span>
          </div>
          <div class="form-group checkbox-group">
            <label>
              <input type="checkbox" v-model="chatData.appearance.charging" />
              充电中
            </label>
          </div>
        </section>

        <!-- 用户管理 -->
        <section class="setting-section">
          <h3>用户管理</h3>
          <div v-for="(user, index) in chatData.users" :key="user.id" class="user-item">
            <div class="user-info">
              <img :src="getUserAvatarUrl(user.avatar)" class="user-avatar-preview" />
              <div>
                <input type="text" v-model="user.name" placeholder="昵称" />
                <input type="text" v-model="user.company" placeholder="公司名（可选）" />
              </div>
            </div>
            <div class="user-actions">
              <label class="radio-label">
                <input type="radio" :checked="user.isMe" @change="setMeUser(user.id)" />
                我
              </label>
              <button @click="removeUser(index)" class="btn-danger">删除</button>
            </div>
          </div>
          <button @click="addUser" class="btn-secondary">添加用户</button>
        </section>

        <!-- 消息编辑 -->
        <section class="setting-section">
          <h3>消息编辑</h3>
          <div v-for="(msg, index) in chatData.messages" :key="index" class="message-item">
            <div class="message-header">
              <span class="message-type">{{ getMessageTypeLabel(msg.type) }}</span>
              <button @click="removeMessage(index)" class="btn-danger btn-sm">删除</button>
            </div>

            <!-- 文字消息 -->
            <div v-if="msg.type === 'text'" class="message-editor">
              <select v-model="msg.userId">
                <option v-for="user in chatData.users" :key="user.id" :value="user.id">
                  {{ user.name }}
                </option>
              </select>
              <textarea v-model="msg.content" placeholder="输入文字内容"></textarea>
            </div>

            <!-- 图片消息 -->
            <div v-if="msg.type === 'image'" class="message-editor">
              <select v-model="msg.userId">
                <option v-for="user in chatData.users" :key="user.id" :value="user.id">
                  {{ user.name }}
                </option>
              </select>
              <input type="text" v-model="msg.file" placeholder="图片文件名" />
            </div>

            <!-- 表情消息 -->
            <div v-if="msg.type === 'emotion'" class="message-editor">
              <select v-model="msg.userId">
                <option v-for="user in chatData.users" :key="user.id" :value="user.id">
                  {{ user.name }}
                </option>
              </select>
              <input type="text" v-model="msg.content" placeholder="表情名称" />
            </div>

            <!-- 通知消息 -->
            <div v-if="msg.type === 'notice'" class="message-editor">
              <input type="text" v-model="msg.content" placeholder="通知内容" />
            </div>

            <!-- 红包消息 -->
            <div v-if="msg.type === 'redpacket'" class="message-editor">
              <select v-model="msg.userId">
                <option v-for="user in chatData.users" :key="user.id" :value="user.id">
                  {{ user.name }}
                </option>
              </select>
              <input type="number" v-model.number="msg.amount" placeholder="金额" />
              <input type="text" v-model="msg.remark" placeholder="备注" />
            </div>

            <!-- 转账消息 -->
            <div v-if="msg.type === 'transfer'" class="message-editor">
              <select v-model="msg.userId">
                <option v-for="user in chatData.users" :key="user.id" :value="user.id">
                  {{ user.name }}
                </option>
              </select>
              <input type="number" v-model.number="msg.amount" placeholder="金额" />
              <input type="text" v-model="msg.remark" placeholder="备注" />
            </div>
          </div>

          <!-- 添加消息按钮 -->
          <div class="add-message-buttons">
            <button @click="addMessage('text')" class="btn-secondary btn-sm">文字</button>
            <button @click="addMessage('image')" class="btn-secondary btn-sm">图片</button>
            <button @click="addMessage('emotion')" class="btn-secondary btn-sm">表情</button>
            <button @click="addMessage('notice')" class="btn-secondary btn-sm">通知</button>
            <button @click="addMessage('redpacket')" class="btn-secondary btn-sm">红包</button>
            <button @click="addMessage('transfer')" class="btn-secondary btn-sm">转账</button>
          </div>
        </section>

        <!-- 操作按钮 -->
        <section class="setting-section">
          <button @click="saveChat" class="btn-primary">保存聊天记录</button>
          <div class="chat-select-row">
            <select v-model="selectedChatFile" @change="loadSelectedChat" class="chat-select">
              <option value="">选择聊天记录...</option>
              <option v-for="chat in chatList" :key="chat.filename" :value="chat.filename">
                {{ chat.filename }}
              </option>
            </select>
            <button @click="refreshChat" class="btn-secondary btn-icon" title="刷新">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>
              </svg>
            </button>
          </div>
        </section>
      </aside>

      <!-- 中间预览区域 -->
      <main class="preview-area">
        <div class="preview-container" ref="previewContainer">
          <!-- 渲染聊天界面组件 -->
          <WechatChatRenderer :chat-data="chatData" ref="chatRenderer" />
        </div>
        <div class="preview-actions">
          <button @click="refreshPreview" class="refresh-btn" title="重新渲染">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
              <path d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>
            </svg>
          </button>
          <button @click="exportImage" class="export-btn">导出截图</button>
        </div>
      </main>

      <!-- 右侧资源面板 -->
      <aside class="resources-panel">
        <h2>资源库</h2>

        <!-- 头像库 -->
        <section class="resource-section">
          <h3>头像库</h3>
          <div class="avatar-grid">
            <div
              v-for="avatar in avatars"
              :key="avatar.filename"
              class="avatar-item"
              @click="selectAvatar(avatar.filename)"
            >
              <img :src="avatar.url" :title="avatar.company" />
            </div>
          </div>
          <div class="upload-section">
            <input type="file" @change="uploadAvatar" accept="image/*" />
          </div>
        </section>

        <!-- 表情包库 -->
        <section class="resource-section">
          <h3>表情包</h3>
          <div class="emoticon-grid">
            <div
              v-for="emoticon in emoticons"
              :key="emoticon.filename"
              class="emoticon-item"
              @click="selectEmoticon(emoticon.name)"
            >
              <img :src="emoticon.url" :title="emoticon.name" />
            </div>
          </div>
        </section>
      </aside>
    </main>
  </div>
</template>

<script>
import axios from 'axios'
import html2canvas from 'html2canvas'
import WechatChatRenderer from './components/WechatChatRenderer.vue'

export default {
  name: 'App',
  components: {
    WechatChatRenderer
  },
  data() {
    return {
      chatData: {
        title: '微信聊天',
        chatType: 'private',
        style: 'android',
        appearance: {
          signal: 4,
          networkType: 'WiFi',
          wifiSignal: 3,
          phoneTime: '14:25',
          charging: false,
          battery: 85,
          earpieceMode: false,
          unreadCount: 0,
          voiceMode: false,
          background: null
        },
        users: [
          { id: 1, name: '我', avatar: 'default_me.png', isMe: true },
          { id: 2, name: '朋友', avatar: 'default_friend.png', isMe: false }
        ],
        messages: [
          { type: 'text', content: '你好！', userId: 2 },
          { type: 'text', content: '你好，有什么事吗？', userId: 1 }
        ]
      },
      avatars: [],
      emoticons: [],
      nextUserId: 3,
      chatList: [],
      selectedChatFile: ''
    }
  },
  mounted() {
    this.loadAvatars()
    this.loadEmoticons()
    this.loadChatList()
  },
  methods: {
    getUserAvatarUrl(avatarFilename) {
      return `/avatars/${avatarFilename}`
    },
    setMeUser(userId) {
      this.chatData.users.forEach(u => {
        u.isMe = (u.id === userId)
      })
    },
    addUser() {
      this.chatData.users.push({
        id: this.nextUserId++,
        name: '新用户',
        avatar: 'default_friend.png',
        isMe: false,
        company: null
      })
    },
    removeUser(index) {
      this.chatData.users.splice(index, 1)
    },
    addMessage(type) {
      const baseMsg = {
        type: type,
        userId: this.chatData.users[0]?.id || 1
      }

      switch(type) {
        case 'text':
          baseMsg.content = '新消息'
          break
        case 'image':
          baseMsg.file = 'image.jpg'
          break
        case 'emotion':
          baseMsg.content = '[表情]'
          break
        case 'notice':
          baseMsg.isSystem = true
          baseMsg.content = '时间通知'
          break
        case 'redpacket':
          baseMsg.amount = 0
          baseMsg.remark = ''
          break
        case 'transfer':
          baseMsg.amount = 0
          baseMsg.remark = ''
          break
      }

      this.chatData.messages.push(baseMsg)
    },
    removeMessage(index) {
      this.chatData.messages.splice(index, 1)
    },
    getMessageTypeLabel(type) {
      const labels = {
        text: '文字',
        image: '图片',
        emotion: '表情',
        notice: '通知',
        redpacket: '红包',
        transfer: '转账',
        file: '文件',
        voice: '语音'
      }
      return labels[type] || type
    },
    async loadAvatars() {
      try {
        const res = await axios.get('/api/avatars')
        this.avatars = res.data.avatars || []
      } catch (e) {
        console.error('加载头像失败:', e)
      }
    },
    async loadEmoticons() {
      try {
        const res = await axios.get('/api/emoticons')
        this.emoticons = res.data.emoticons || []
      } catch (e) {
        console.error('加载表情包失败:', e)
      }
    },
    async uploadAvatar(event) {
      const file = event.target.files[0]
      if (!file) return

      const formData = new FormData()
      formData.append('file', file)

      try {
        await axios.post('/api/avatars', formData)
        this.loadAvatars()
      } catch (e) {
        console.error('上传头像失败:', e)
        alert('上传失败：' + e.message)
      }
    },
    selectAvatar(filename) {
      // 可以添加到当前用户或新建用户
      const lastUser = this.chatData.users[this.chatData.users.length - 1]
      if (lastUser.isMe) {
        this.addUser()
      }
      this.chatData.users[this.chatData.users.length - 1].avatar = filename
    },
    selectEmoticon(name) {
      this.addMessage('emotion')
      const lastMsg = this.chatData.messages[this.chatData.messages.length - 1]
      lastMsg.content = name
    },
    async saveChat() {
      try {
        await axios.post('/api/chats', this.chatData)
        alert('聊天记录已保存')
      } catch (e) {
        console.error('保存失败:', e)
        alert('保存失败：' + e.message)
      }
    },
    async loadChatList() {
      try {
        const res = await axios.get('/api/chats')
        this.chatList = res.data.chats || []
      } catch (e) {
        console.error('加载聊天列表失败:', e)
      }
    },
    async loadSelectedChat() {
      if (!this.selectedChatFile) return
      try {
        const chatRes = await axios.get(`/api/chats/${this.selectedChatFile}`)
        this.chatData = chatRes.data
      } catch (e) {
        console.error('加载聊天记录失败:', e)
        alert('加载失败：' + e.message)
      }
    },
    refreshChat() {
      if (!this.selectedChatFile) {
        alert('请先选择一个聊天记录')
        return
      }
      this.loadSelectedChat()
    },
    refreshPreview() {
      // 强制重新渲染预览
      const container = this.$refs.previewContainer
      if (container) {
        container.style.opacity = '0.5'
        setTimeout(() => {
          container.style.opacity = '1'
        }, 100)
      }
    },
    async loadChats() {
      try {
        const res = await axios.get('/api/chats')
        const chats = res.data.chats
        if (chats.length === 0) {
          alert('没有聊天记录')
          return
        }
        // 加载第一个聊天记录
        const firstChat = chats[0].filename
        const chatRes = await axios.get(`/api/chats/${firstChat}`)
        this.chatData = chatRes.data
        alert(`已加载：${firstChat}`)
      } catch (e) {
        console.error('加载失败:', e)
        alert('加载失败：' + e.message)
      }
    },
    async exportImage() {
      try {
        // 只导出聊天界面，不包括预览区域的背景
        const element = this.$refs.chatRenderer.$el
        const canvas = await html2canvas(element, {
          useCORS: true,
          backgroundColor: '#f5f5f5',
          width: element.scrollWidth,
          height: element.scrollHeight
        })

        const imageData = canvas.toDataURL('image/jpeg', 0.95)

        // 生成文件名
        const filename = `export_${new Date().getTime()}.jpg`

        // 保存到后端
        await axios.post('/api/export', {
          filename: filename,
          imageData: imageData
        })

        // 下载
        const link = document.createElement('a')
        link.download = filename
        link.href = imageData
        link.click()

        alert('导出成功！')
      } catch (e) {
        console.error('导出失败:', e)
        alert('导出失败：' + e.message)
      }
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

#app {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.app-main {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.settings-panel,
.resources-panel {
  width: 320px;
  background: white;
  border-right: 1px solid #e0e0e0;
  overflow-y: auto;
  padding: 16px;
}

.resources-panel {
  border-right: none;
  border-left: 1px solid #e0e0e0;
}

.setting-section,
.resource-section {
  margin-bottom: 24px;
}

.setting-section h3,
.resource-section h3 {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

.form-group {
  margin-bottom: 12px;
}

.form-group label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.form-group input[type="text"],
.form-group input[type="number"],
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
}

.form-group textarea {
  min-height: 60px;
  resize: vertical;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.user-item,
.message-item {
  background: #f9f9f9;
  border-radius: 4px;
  padding: 8px;
  margin-bottom: 8px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-avatar-preview {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.user-info input {
  width: 100%;
  padding: 4px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 12px;
  margin-bottom: 4px;
}

.user-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.message-type {
  font-size: 12px;
  color: #666;
  background: #e0e0e0;
  padding: 2px 8px;
  border-radius: 4px;
}

.message-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.message-editor select,
.message-editor input,
.message-editor textarea {
  padding: 6px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 12px;
}

.add-message-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
}

.btn-primary,
.btn-secondary,
.btn-success,
.btn-danger {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  width: 100%;
}

.btn-primary {
  background: #07c160;
  color: white;
}

.btn-secondary {
  background: #e0e0e0;
  color: #333;
}

.btn-success {
  background: #07c160;
  color: white;
}

.btn-danger {
  background: #ff4d4f;
  color: white;
}

.btn-sm {
  padding: 4px 8px;
  font-size: 12px;
  width: auto;
}

.preview-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #e8e8e8;
  padding: 16px;
  overflow: auto;
  position: relative;
}

.preview-container {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  align-self: flex-start;
  transition: opacity 0.3s;
}

.preview-actions {
  position: absolute;
  bottom: 16px;
  right: 16px;
  display: flex;
  gap: 8px;
  align-items: center;
}

.refresh-btn {
  width: 40px;
  height: 40px;
  background: #f0f0f0;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.refresh-btn:hover {
  background: #e0e0e0;
}

.export-btn {
  padding: 10px 20px;
  background: #07c160;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  transition: background 0.2s;
}

.export-btn:hover {
  background: #06ad56;
}

.chat-select-row {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.chat-select {
  flex: 1;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  background: #fff;
  cursor: pointer;
}

.btn-icon {
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: auto;
}

.avatar-grid,
.emoticon-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.avatar-item,
.emoticon-item {
  cursor: pointer;
  border-radius: 4px;
  overflow: hidden;
  border: 2px solid transparent;
  transition: border-color 0.2s;
}

.avatar-item:hover,
.emoticon-item:hover {
  border-color: #07c160;
}

.avatar-item img,
.emoticon-item img {
  width: 100%;
  height: 60px;
  object-fit: cover;
}

.emoticon-item img {
  height: 60px;
  object-fit: contain;
  background: #f5f5f5;
}

.upload-section {
  margin-top: 8px;
}

.upload-section input {
  width: 100%;
}
</style>
