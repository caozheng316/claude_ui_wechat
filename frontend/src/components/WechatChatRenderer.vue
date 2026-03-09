<template>
  <div class="wechat-chat" :class="chatData.style">
    <!-- 状态栏 (仅 Android 风格显示) -->
    <div class="status-bar" v-if="chatData.style === 'android'">
      <div class="status-bar-left">
        <span class="time">{{ chatData.appearance.phoneTime }}</span>
      </div>
      <div class="status-bar-right">
        <span class="signal" v-if="chatData.appearance.networkType !== 'WiFi'">
          <span v-for="i in 4" :key="i" class="signal-bar" :class="{ active: i <= chatData.appearance.signal }"></span>
        </span>
        <span class="network">{{ chatData.appearance.networkType }}</span>
        <span class="wifi-signal" v-if="chatData.appearance.networkType === 'WiFi'">
          <span v-for="i in 3" :key="i" class="wifi-bar" :class="{ active: i <= chatData.appearance.wifiSignal }"></span>
        </span>
        <span class="battery">
          <svg class="battery-icon" viewBox="0 0 24 24" :class="{ charging: chatData.appearance.charging }">
            <rect x="2" y="7" width="16" height="10" rx="2" ry="2" fill="none" stroke="currentColor" stroke-width="2"/>
            <rect x="4" y="9" :height="chatData.appearance.battery * 0.06" width="4" rx="1" fill="currentColor"/>
            <path d="M22 10v4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span class="battery-percent">{{ chatData.appearance.battery }}</span>
        </span>
      </div>
    </div>

    <!-- 标题栏 -->
    <div class="title-bar">
      <div class="title-bar-left">
        <button class="back-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <path d="M15 18l-6-6 6-6"/>
          </svg>
        </button>
      </div>
      <div class="title-bar-center">
        <span class="title">{{ chatData.title }}</span>
        <span class="unread" v-if="chatData.appearance.unreadCount > 0">
          {{ chatData.appearance.unreadCount }}
        </span>
      </div>
      <div class="title-bar-right">
        <button class="more-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <circle cx="5" cy="12" r="2"/>
            <circle cx="12" cy="12" r="2"/>
            <circle cx="19" cy="12" r="2"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- 聊天内容区域 -->
    <div class="chat-content">
      <TransitionGroup name="list" tag="div" class="message-list">
        <!-- 消息列表 -->
        <div
          v-for="(msg, index) in chatData.messages"
          :key="getIndexKey(index)"
          class="message-wrapper"
          :class="{
            'dragging-over': dragOverIndex === index && isDragging && dragIndex !== index
          }"
        >
          <!-- 消息项 -->
          <div
            class="message-item"
            :class="{
              'message-me': msg.isMe,
              'editing': editingIndex === index,
              'is-dragging': isDragging && dragIndex === index
            }"
            @mouseenter="hoverIndex = index"
            @mouseleave="hoverIndex = null"
          >
            <!-- 通知消息 -->
            <div v-if="msg.type === 'notice'" class="notice-message">
              <span>{{ msg.content }}</span>
            </div>

            <!-- 其他消息类型 -->
            <template v-else>
              <!-- 头像 - 色块表示 -->
              <div class="message-avatar-wrapper">
                <div class="message-avatar"
                     :style="{ background: getAvatarColor(msg.userId) }">
                  <!-- 悬停操作按钮：设为我/不是我 -->
                  <div class="avatar-actions" v-if="hoverIndex === index">
                    <button v-if="!msg.isMe" @click="setMeMessage(index)" class="avatar-action-btn" title="设为我">
                      设为我
                    </button>
                    <button v-else @click="setNotMeMessage(index)" class="avatar-action-btn" title="不是我">
                      不是我
                    </button>
                  </div>
                </div>
              </div>

              <!-- 消息气泡 -->
              <div class="message-bubble-wrapper">
                <!-- 群聊显示昵称 -->
                <div v-if="chatData.chatType === 'group'" class="message-sender">
                  {{ getUserName(msg.userId) }}
                </div>

                <!-- 消息气泡内容 -->
                <div class="message-bubble text-bubble">
                  <!-- 编辑模式 -->
                  <template v-if="editingIndex === index">
                    <textarea
                      ref="editInput"
                      v-model="editTempContent"
                      class="edit-textarea"
                      @keydown.enter.exact.prevent="saveEdit(index)"
                      @keydown.escape="cancelEdit"
                    ></textarea>
                    <div class="edit-actions">
                      <button @click="saveEdit(index)" class="btn-save">✓</button>
                      <button @click="cancelEdit" class="btn-cancel">✗</button>
                    </div>
                  </template>
                  <!-- 显示模式 -->
                  <template v-else>
                    <!-- 根据消息类型渲染不同内容 -->
                    <component
                      :is="getMessageComponent(msg.type)"
                      :message="msg"
                      :chat-data="chatData"
                    />
                    <!-- 悬停操作按钮：编辑/删除/拖拽 -->
                    <div class="message-actions" v-if="hoverIndex === index && !isDragging">
                      <button @click="openEditDialog(index)" class="action-btn edit" title="编辑">✏️</button>
                      <button @click="confirmDelete(index)" class="action-btn delete" title="删除">🗑️</button>
                      <button
                        class="action-btn drag-handle"
                        title="拖拽排序"
                        @mousedown.stop="startDrag($event, index)"
                        @mouseup.stop="endDrag"
                        @mouseleave.stop="endDrag"
                      >⋮⋮</button>
                    </div>
                  </template>
                </div>
              </div>
            </template>
          </div>
        </div>

        <!-- 底部占位 -->
        <div class="message-spacer"></div>
      </TransitionGroup>
    </div>

    <!-- 底部输入栏 -->
    <div class="chat-footer">
      <!-- 语音图标 -->
      <button class="footer-icon-btn">
        <svg width="28" height="28" viewBox="0 0 1024 1024" fill="currentColor">
          <path d="M593.024 234.496l-46.165333 46.229333c0.106667 0.085333 0.149333 0.149333 0.277333 0.234667 127.552 127.658667 127.552 334.677333 0 462.336l46.122667 46.250667c153.045333-153.194667 153.045333-401.621333 0-554.816C593.173333 234.666667 593.130667 234.56 593.024 234.496z"/>
          <path d="M500.885333 327.189333c-0.042667-0.085333-0.128-0.149333-0.234667-0.213333l-46.165333 46.229333c0.042667 0.085333 0.128 0.149333 0.234667 0.256 76.48 76.565333 76.48 200.789333 0 277.397333l46.144 46.229333C603.008 595.008 603.008 429.333333 500.885333 327.189333z"/>
          <path d="M408.32 419.434667l-92.394667 92.458667 92.629333 92.714667c51.008-51.114667 51.008-133.888 0-184.938667C408.469333 419.584 408.362667 419.52 408.32 419.434667z"/>
          <path d="M512 0C229.696 0 0 229.696 0 512c0 282.282667 229.696 512 512 512 282.282667 0 512-229.717333 512-512C1024 229.696 794.282667 0 512 0zM512 981.290667C253.226667 981.290667 42.688 770.773333 42.688 512S253.226667 42.688 512 42.688 981.290667 253.226667 981.290667 512 770.773333 981.290667 512 981.290667z"/>
        </svg>
      </button>

      <!-- 输入框 -->
      <div class="chat-input">
        <input type="text" placeholder="" />
      </div>

      <!-- 表情图标 -->
      <button class="footer-icon-btn">
        <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="lucide-laugh-icon">
          <circle cx="12" cy="12" r="10"/>
          <path d="M18 13a6 6 0 0 1-6 5 6 6 0 0 1-6-5h12Z"/>
          <circle cx="9" cy="9" r="1.8" fill="currentColor" stroke="none"/>
          <circle cx="15" cy="9" r="1.8" fill="currentColor" stroke="none"/>
        </svg>
      </button>

      <!-- 加号图标 -->
      <button class="footer-icon-btn">
        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <circle cx="12" cy="12" r="10"/>
          <path d="M12 8v8M8 12h8"/>
        </svg>
      </button>
    </div>

    <!-- 编辑消息弹窗 -->
    <EditMessageDialog
      v-if="editingMessageIndex !== null"
      :message="chatData.messages[editingMessageIndex]"
      @save="saveEditFromDialog"
      @close="editingMessageIndex = null"
    />
  </div>
</template>

<script>
import { useChatStore } from '../stores/chatStore'
import EditMessageDialog from './EditMessageDialog.vue'

// 消息类型组件
const TextMessage = {
  name: 'TextMessage',
  props: ['message'],
  template: `<div class="text-content">{{ message.content || message.data?.content }}</div>`
}

const ImageMessage = {
  name: 'ImageMessage',
  props: ['message'],
  template: `
    <div class="image-content">
      <img :src="message.data?.file" :alt="message.data?.fileName" style="max-width: 200px; border-radius: 8px;" />
      <div v-if="message.data?.fileName" class="image-name">{{ message.data.fileName }}</div>
    </div>
  `
}

const PlaceholderMessage = {
  name: 'PlaceholderMessage',
  props: ['message'],
  template: `<div class="placeholder-content">[{{ message.type }} 消息类型开发中...]</div>`
}

const NoticeMessage = {
  name: 'NoticeMessage',
  props: ['message'],
  template: `<span class="notice-text">{{ message.content }}</span>`
}

export default {
  name: 'WechatChatRenderer',
  props: {
    chatData: {
      type: Object,
      required: true,
      default: () => ({
        title: '微信聊天',
        chatType: 'private',
        style: 'android',
        appearance: {
          phoneTime: '14:25',
          signal: 4,
          networkType: 'WiFi',
          wifiSignal: 3,
          battery: 85,
          charging: false,
          unreadCount: 0
        },
        users: [],
        messages: []
      })
    }
  },
  emits: ['add-message', 'edit-message', 'delete-message'],
  components: {
    EditMessageDialog,
    TextMessage,
    ImageMessage,
    PlaceholderMessage,
    NoticeMessage
  },
  setup() {
    const store = useChatStore()
    return { store }
  },
  data() {
    return {
      hoverIndex: null,
      editingIndex: -1,
      editTempContent: '',
      editingMessageIndex: null,  // 弹窗编辑模式
      // 拖拽相关
      isDragging: false,
      dragIndex: null,
      dragOverIndex: null,
      dragStartY: 0
    }
  },
  computed: {},
  watch: {},
  methods: {
    // 获取消息的唯一 key（用于 TransitionGroup 动画）
    getIndexKey(index) {
      const msg = this.chatData.messages[index]
      return `${msg.type}-${msg.userId}-${index}`
    },

    // 根据消息类型获取对应的组件
    getMessageComponent(type) {
      const componentMap = {
        text: 'TextMessage',
        image: 'ImageMessage',
        voice: 'PlaceholderMessage',
        redpacket: 'PlaceholderMessage',
        transfer: 'PlaceholderMessage',
        emotion: 'PlaceholderMessage',
        file: 'PlaceholderMessage',
        time: 'PlaceholderMessage',
        notice: 'NoticeMessage'
      }
      return componentMap[type] || 'TextMessage'
    },

    getUser(userId) {
      return this.chatData.users.find(u => u.id === userId)
    },
    getUserName(userId) {
      const user = this.getUser(userId)
      return user?.name || '未知用户'
    },
    getUserAvatar(userId) {
      const user = this.getUser(userId)
      const avatar = user?.avatar || 'default_friend.png'
      return `/avatars/${avatar}`
    },
    isEnterpriseUser(userId) {
      const user = this.getUser(userId)
      return !!user?.company
    },
    getAvatarColor(userId) {
      const colors = ['#fef3c7', '#fde68a', '#fcd34d', '#fbbf24']
      const index = (userId - 1) % colors.length
      return colors[index]
    },

    // 设这条消息为"我"（移到右侧）
    setMeMessage(index) {
      this.store.updateMessage(index, { isMe: true })
    },

    // 设这条消息为"不是我"（移到左侧）
    setNotMeMessage(index) {
      this.store.updateMessage(index, { isMe: false })
    },

    // 打开编辑弹窗
    openEditDialog(index) {
      this.editingMessageIndex = index
    },

    // 从弹窗保存编辑
    saveEditFromDialog(updates) {
      if (this.editingMessageIndex !== null) {
        this.store.updateMessage(this.editingMessageIndex, updates)
        this.editingMessageIndex = null
      }
    },

    // 开始编辑（原地）
    startEdit(index) {
      this.editingIndex = index
      this.editTempContent = this.chatData.messages[index].content
      this.$nextTick(() => {
        if (this.$refs.editInput) {
          this.$refs.editInput.focus()
        }
      })
    },

    // 保存编辑（原地）
    saveEdit(index) {
      const content = this.editTempContent.trim()
      if (content) {
        this.$emit('edit-message', index, content)
      }
      this.editingIndex = -1
      this.editTempContent = ''
    },

    // 取消编辑
    cancelEdit() {
      this.editingIndex = -1
      this.editTempContent = ''
    },

    // 确认删除
    confirmDelete(index) {
      if (confirm('确定要删除这条消息吗？')) {
        this.$emit('delete-message', index)
      }
    },


    // ============ 拖拽排序（仅手柄触发）============
    startDrag(event, index) {
      event.preventDefault()
      this.isDragging = true
      this.dragIndex = index
      this.dragStartY = event.clientY
      this.hoverIndex = null

      // 添加全局事件监听
      document.addEventListener('mousemove', this.onGlobalMouseMove)
      document.addEventListener('mouseup', this.onGlobalMouseUp)
    },

    onGlobalMouseMove(event) {
      // 根据鼠标位置计算拖拽目标索引
      const messageWrappers = document.querySelectorAll('.message-wrapper')
      let closestIndex = null
      let closestDistance = Infinity

      messageWrappers.forEach((wrapper, idx) => {
        if (idx === this.dragIndex) return
        const rect = wrapper.getBoundingClientRect()
        const midY = rect.top + rect.height / 2
        const distance = event.clientY - midY

        if (Math.abs(distance) < Math.abs(closestDistance) && distance < 0) {
          closestDistance = distance
          closestIndex = idx
        }
      })

      if (closestIndex !== null) {
        this.dragOverIndex = closestIndex
      }
    },

    onGlobalMouseUp() {
      this.endDrag()
      document.removeEventListener('mousemove', this.onGlobalMouseMove)
      document.removeEventListener('mouseup', this.onGlobalMouseUp)
    },

    endDrag() {
      if (this.isDragging && this.dragIndex !== null && this.dragOverIndex !== null) {
        if (this.dragIndex !== this.dragOverIndex) {
          this.store.moveMessage(this.dragIndex, this.dragOverIndex)
        }
      }
      this.isDragging = false
      this.dragIndex = null
      this.dragOverIndex = null
    }
  }
}
</script>

<style scoped>
/* ========================================
   主容器
   ======================================== */
.wechat-chat {
  width: 375px;
  height: 812px;
  background: rgb(243, 243, 243);
  display: flex;
  flex-direction: column;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: 16px;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  position: relative;
}

/* ========================================
   状态栏
   ======================================== */
.status-bar {
  height: 47px;
  background: rgb(243, 243, 243);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  color: rgb(0, 0, 0);
  font-size: 14px;
  font-weight: 500;
  flex-shrink: 0;
}

.status-bar-left,
.status-bar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.time {
  font-weight: 500;
}

.signal-bar {
  display: inline-block;
  width: 3px;
  background: rgb(0, 0, 0);
  margin-right: 1px;
  border-radius: 1px;
}

.signal-bar.active {
  opacity: 1;
}

.signal-bar:not(.active) {
  background: rgb(180, 180, 180);
}

.signal-bar:nth-child(1) { height: 4px; }
.signal-bar:nth-child(2) { height: 6px; }
.signal-bar:nth-child(3) { height: 8px; }
.signal-bar:nth-child(4) { height: 10px; }

.wifi-bar {
  display: inline-block;
  width: 4px;
  background: rgb(180, 180, 180);
  margin-right: 2px;
  border-radius: 1px 1px 0 0;
}

.wifi-bar.active {
  background: rgb(0, 0, 0);
}

.wifi-bar:nth-child(1) { height: 4px; }
.wifi-bar:nth-child(2) { height: 6px; }
.wifi-bar:nth-child(3) { height: 8px; }

.network {
  font-size: 12px;
}

.battery {
  display: flex;
  align-items: center;
  gap: 4px;
}

.battery-icon {
  width: 24px;
  height: 12px;
  color: rgb(0, 0, 0);
}

.battery-icon.charging {
  color: rgb(7, 193, 96);
}

.battery-percent {
  font-size: 12px;
  font-weight: 500;
}

/* ========================================
   标题栏
   ======================================== */
.title-bar {
  height: 50px;
  background: rgb(243, 243, 243);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  border-bottom: 1px solid rgb(229, 229, 229);
  flex-shrink: 0;
}

.title-bar-left,
.title-bar-right {
  width: 40px;
}

.title-bar-center {
  flex: 1;
  text-align: center;
  position: relative;
}

.title {
  font-size: 17px;
  font-weight: 500;
  color: rgb(0, 0, 0);
}

.unread {
  position: absolute;
  top: -4px;
  right: -24px;
  background: rgb(255, 77, 79);
  color: white;
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 10px;
  min-width: 18px;
  text-align: center;
}

.back-btn,
.more-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  color: rgb(0, 0, 0);
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-btn:hover,
.more-btn:hover {
  background: rgba(0, 0, 0, 0.05);
  border-radius: 4px;
}

/* ========================================
   聊天内容区域
   ======================================== */
.chat-content {
  flex: 1;
  overflow-y: auto;
  padding: 12px 12px 0;
  background: rgb(243, 243, 243);
}

.message-list {
  display: flex;
  flex-direction: column;
}

/* TransitionGroup 动画 */
.list-move,
.list-enter-active,
.list-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateY(30px);
}

/* 确保离开的项目不影响布局 */
.list-leave-active {
  position: absolute;
}

.message-wrapper {
  position: relative;
}

.message-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 8px 4px;
  margin-bottom: 4px;
  position: relative;
  transition: transform 0.2s ease;
}

/* 拖拽占位符效果 */
.message-wrapper.dragging-over::after {
  content: '';
  position: absolute;
  top: -2px;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #07c160, #06ad56);
  border-radius: 2px;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

.message-item.is-dragging {
  opacity: 0.5;
  transform: scale(1.02);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  z-index: 100;
}

.message-item.message-me {
  flex-direction: row-reverse;
}

.message-item.message-me .message-bubble-wrapper {
  align-items: flex-end;
}

.message-spacer {
  height: 8px;
  flex-shrink: 0;
}

/* 通知消息 */
.notice-message {
  text-align: center;
  padding: 8px 0;
  margin: 8px 0;
  width: 100%;
}

.notice-message span {
  background: rgba(0, 0, 0, 0.1);
  color: rgb(130, 130, 130);
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 13px;
}

/* 头像 - 色块 */
.message-avatar-wrapper {
  position: relative;
  flex-shrink: 0;
}

.message-avatar {
  position: relative;
  width: 40px;
  height: 40px;
  border-radius: 6px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.message-avatar:hover {
  opacity: 0.8;
}

/* 消息气泡 */
.message-bubble-wrapper {
  display: flex;
  flex-direction: column;
  max-width: 75%;
}

.message-bubble-wrapper:hover .message-bubble {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message-sender {
  font-size: 12px;
  color: rgb(130, 130, 130);
  margin-bottom: 4px;
  padding: 0 4px;
}

.message-bubble {
  padding: 10px 14px;
  font-size: 16px;
  line-height: 1.4;
  color: rgb(0, 0, 0);
  word-break: break-word;
  white-space: pre-wrap;
  display: inline-block;
  position: relative;
  background: rgb(255, 255, 255);
  border-radius: 10px;
}

.message-item:not(.message-me) .message-bubble {
  background: rgb(255, 255, 255);
  border-top-left-radius: 4px !important;
}

.message-item.message-me .message-bubble {
  background: rgb(149, 236, 105);
  border-top-right-radius: 4px !important;
}

.text-content {
  font-size: 16px;
  line-height: 1.4;
  color: rgb(0, 0, 0);
}

/* 图片消息 */
.image-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.image-content img {
  max-width: 200px;
  border-radius: 8px;
  cursor: pointer;
}

.image-name {
  font-size: 12px;
  color: rgb(130, 130, 130);
}

/* 占位消息 */
.placeholder-content {
  font-size: 14px;
  color: rgb(130, 130, 130);
  font-style: italic;
}

/* 通知消息 */
.notice-text {
  background: rgba(0, 0, 0, 0.1);
  color: rgb(130, 130, 130);
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 13px;
}

/* 编辑模式 */
.edit-textarea {
  width: 100%;
  min-width: 200px;
  min-height: 60px;
  padding: 8px;
  border: 2px solid rgb(7, 193, 96);
  border-radius: 4px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
  outline: none;
}

.edit-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.btn-save,
.btn-cancel {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  font-weight: bold;
}

.btn-save {
  background: rgb(7, 193, 96);
  color: white;
}

.btn-cancel {
  background: rgb(224, 224, 224);
  color: rgb(51, 51, 51);
}

/* 悬停操作按钮 */
.message-actions {
  position: absolute;
  top: -8px;
  right: 8px;
  display: flex;
  gap: 4px;
  background: white;
  padding: 4px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.message-item.message-me .message-actions {
  right: auto;
  left: 8px;
}

.action-btn {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  background: transparent;
}

.action-btn.drag-handle {
  cursor: grab;
  font-size: 16px;
  opacity: 0.6;
}

.action-btn.drag-handle:hover {
  opacity: 1;
  background: #f5f5f5;
}

.action-btn.edit:hover {
  background: rgb(240, 255, 240);
}

.action-btn.delete:hover {
  background: rgb(255, 240, 240);
}

/* ========================================
   底部输入栏
   ======================================== */
.chat-footer {
  background: rgb(247, 247, 247);
  border-top: 1px solid rgb(229, 229, 229);
  display: flex;
  align-items: center;
  padding: 8px 12px;
  gap: 12px;
  min-height: 56px;
  flex-shrink: 0;
}

.footer-icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  color: rgb(40, 40, 40);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.footer-icon-btn:hover {
  color: rgb(100, 100, 100);
}

.chat-input {
  flex: 1;
}

.chat-input input {
  width: 100%;
  height: 40px;
  padding: 0 16px;
  border: none;
  border-radius: 8px;
  background: rgb(255, 255, 255);
  font-size: 16px;
  color: rgb(0, 0, 0);
  outline: none;
}

.chat-input input::placeholder {
  color: rgb(180, 180, 180);
}

/* 头像操作按钮 */
.avatar-actions {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
}

.message-avatar:hover .avatar-actions {
  opacity: 1;
}

.avatar-action-btn {
  color: white;
  font-size: 12px;
  background: transparent;
  border: 1px solid white;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  white-space: nowrap;
}

.avatar-action-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

/* ========================================
   滚动条
   ======================================== */
.chat-content::-webkit-scrollbar {
  width: 0;
  display: none;
}

.chat-content {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
