<template>
  <div class="wechat-chat" :class="chatData.style">
    <!-- 状态栏 (仅 Android 风格显示) -->
    <div class="status-bar" v-if="chatData.style === 'android'" @mouseenter="hoverStatusBar = true" @mouseleave="hoverStatusBar = false">
      <div class="status-bar-left">
        <!-- 时间显示 -->
        <span class="time">
          {{ chatData.appearance.phoneTime }}
        </span>
      </div>
      <!-- 状态栏编辑按钮（悬浮显示在中间） -->
      <div class="status-bar-actions" v-if="hoverStatusBar">
        <button @click="editStatusBar" class="status-bar-action-btn" title="编辑状态栏">✏️</button>
      </div>
      <div class="status-bar-right">
        <!-- 信号显示 -->
        <span class="signal" v-if="chatData.appearance.networkType !== 'WiFi'">
          <span v-for="i in 4" :key="i" class="signal-bar" :class="{ active: i <= chatData.appearance.signal }"></span>
        </span>
        <!-- 网络类型显示 -->
        <span class="network">{{ chatData.appearance.networkType }}</span>
        <!-- WiFi 信号显示 -->
        <span class="wifi-signal" v-if="chatData.appearance.networkType === 'WiFi'">
          <span v-for="i in 3" :key="i" class="wifi-bar" :class="{ active: i <= chatData.appearance.wifiSignal }"></span>
        </span>
        <!-- 电池显示 -->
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
      <!-- 标题栏中心：聊天标题 + 听筒模式图标 -->
      <div class="title-bar-center" @mouseenter="hoverTitleIndex = true" @mouseleave="hoverTitleIndex = false">
        <span class="title">{{ chatData.title }}</span>
        <!-- 听筒模式图标（选中时显示） -->
        <span v-if="chatData.appearance.earpieceMode" class="earpiece-icon" title="听筒模式">🔇</span>
        <!-- 悬停编辑按钮 -->
        <div class="title-actions" v-if="hoverTitleIndex">
          <button @click="editTitle" class="title-action-btn" title="编辑标题">✏️</button>
        </div>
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
    <div class="chat-content" :style="chatBackgroundStyle">
      <TransitionGroup name="list" tag="div" class="message-list" :appear="true">
        <!-- 消息列表 -->
        <div
          v-for="(msg, index) in chatData.messages"
          :key="msg.id || getIndexKey(index)"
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
          >
            <!-- 通知消息（时间提示等） -->
            <div v-if="msg.type === 'notice'" class="notice-message-wrapper" @mouseenter="hoverBubbleIndex = index" @mouseleave="hoverBubbleIndex = null">
              <!-- 编辑模式 -->
              <template v-if="editingIndex === index">
                <div class="notice-message">
                  <textarea
                    ref="editInput"
                    v-model="editTempContent"
                    class="edit-notice-textarea"
                    @keydown.enter.exact.prevent="saveEdit(index)"
                    @keydown.escape="cancelEdit"
                  ></textarea>
                  <div class="edit-actions">
                    <button @click="saveEdit(index)" class="btn-save">✓</button>
                    <button @click="cancelEdit" class="btn-cancel">✗</button>
                  </div>
                </div>
              </template>
              <!-- 显示模式 -->
              <template v-else>
                <div class="notice-message">
                  <span>{{ msg.content }}</span>
                </div>
                <!-- 悬停操作按钮：编辑/删除/拖拽 -->
                <div class="notice-actions" v-if="hoverBubbleIndex === index && !isDragging">
                  <button @click="startEdit(index)" class="action-btn edit" title="编辑">✏️</button>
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

            <!-- 其他消息类型 -->
            <template v-else>
              <!-- 头像 -->
              <div class="message-avatar-wrapper" @mouseenter="hoverAvatarIndex = index" @mouseleave="hoverAvatarIndex = null">
                <img
                  class="message-avatar"
                  :src="getUserAvatar(msg.userId)"
                  :alt="getUserName(msg.userId)"
                >
                <!-- 悬停操作按钮：设为我/不是我 -->
                <div class="avatar-actions" v-if="hoverAvatarIndex === index">
                  <button v-if="!msg.isMe" @click="setMeMessage(index)" class="avatar-action-btn" title="设为我">
                    设为我
                  </button>
                  <button v-else @click="setNotMeMessage(index)" class="avatar-action-btn" title="不是我">
                    不是我
                  </button>
                </div>
              </div>

              <!-- 消息气泡 -->
              <div class="message-bubble-wrapper">
                <!-- 群聊显示昵称 -->
                <div v-if="chatData.chatType === 'group'" class="message-sender">
                  {{ getUserName(msg.userId) }}
                </div>

                <!-- 消息气泡内容 -->
                <div class="message-bubble text-bubble" @mouseenter="hoverBubbleIndex = index" @mouseleave="hoverBubbleIndex = null">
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
                    <div class="message-actions" v-if="hoverBubbleIndex === index && !isDragging">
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
import { h } from 'vue'
import EditMessageDialog from './EditMessageDialog.vue'

// 消息类型组件
const TextMessage = {
  name: 'TextMessage',
  props: ['message'],
  render() {
    return h('div', { class: 'text-content' }, this.message.content)
  }
}

const ImageMessage = {
  name: 'ImageMessage',
  props: ['message'],
  data() {
    return {
      loading: true,
      error: false,
      previewOpen: false
    }
  },
  template: `
    <div class="image-content">
      <div v-if="loading" class="image-loading">
        <span class="loading-spinner">⏳</span>
        <span class="loading-text">加载中...</span>
      </div>
      <div v-else-if="error" class="image-error">
        <span class="error-icon">❌</span>
        <span class="error-text">图片加载失败</span>
      </div>
      <img 
        v-else
        :src="message.data?.file" 
        :alt="message.data?.fileName || '图片'" 
        class="message-image"
        @load="loading = false"
        @error="handleError"
        @click="openPreview"
      />
      <div v-if="message.data?.fileName && !loading" class="image-name">{{ message.data.fileName }}</div>
      
      <!-- 图片预览模态框 -->
      <div v-if="previewOpen" class="image-preview-modal" @click.self="closePreview">
        <div class="preview-content">
          <img :src="message.data?.file" :alt="message.data?.fileName || '图片'" />
          <button class="preview-close" @click="closePreview">✕</button>
        </div>
      </div>
    </div>
  `,
  methods: {
    handleError() {
      this.loading = false
      this.error = true
    },
    openPreview() {
      this.previewOpen = true
    },
    closePreview() {
      this.previewOpen = false
    }
  }
}

const PlaceholderMessage = {
  name: 'PlaceholderMessage',
  props: ['message'],
  template: `<div class="placeholder-content">[{{ message.type }} 消息类型开发中...]</div>`
}

const RedPacketMessage = {
  name: 'RedPacketMessage',
  props: ['message'],
  template: `
    <div class="redpacket-content">
      <div class="redpacket-header">
        <div class="redpacket-icon">🧧</div>
        <span class="redpacket-label">微信红包</span>
      </div>
      <div class="redpacket-body">
        <span class="redpacket-remark">{{ message.data?.remark || '恭喜发财，大吉大利' }}</span>
      </div>
      <div class="redpacket-footer">
        <span class="redpacket-amount">¥{{ formatAmount(message.data?.amount) }}</span>
      </div>
    </div>
  `,
  methods: {
    formatAmount(amount) {
      if (!amount || amount === 0) return '0.00'
      return Number(amount).toFixed(2)
    }
  }
}

const TransferMessage = {
  name: 'TransferMessage',
  props: ['message'],
  template: `
    <div class="transfer-content">
      <div class="transfer-header">
        <div class="transfer-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1.41 16.09V20h-2.67v-1.93c-1.71-.36-3.16-1.46-3.27-3.4h1.96c.1 1.05.82 1.87 2.65 1.87 1.96 0 2.4-.98 2.4-1.59 0-.83-.44-1.61-2.67-2.14-2.48-.6-4.18-1.62-4.18-3.67 0-1.72 1.39-2.84 3.11-3.21V4h2.67v1.95c1.86.45 2.79 1.86 2.85 3.39H14.3c-.05-1.11-.64-1.87-2.22-1.87-1.5 0-2.4.68-2.4 1.64 0 .84.65 1.39 2.67 1.91s4.18 1.39 4.18 3.91c-.01 1.83-1.38 2.83-3.12 3.16z"/>
          </svg>
        </div>
        <span class="transfer-label">微信转账</span>
      </div>
      <div class="transfer-body">
        <span class="transfer-amount">¥{{ formatAmount(message.data?.amount) }}</span>
        <span class="transfer-remark" v-if="message.data?.remark">{{ message.data.remark }}</span>
      </div>
    </div>
  `,
  methods: {
    formatAmount(amount) {
      if (!amount || amount === 0) return '0.00'
      return Number(amount).toFixed(2)
    }
  }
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
    RedPacketMessage,
    TransferMessage,
    NoticeMessage
  },
  setup() {
    const store = useChatStore()
    return { store }
  },
  data() {
    return {
      hoverAvatarIndex: null,   // 头像悬停状态
      hoverBubbleIndex: null,   // 气泡悬停状态
      hoverTitleIndex: false,   // 标题栏悬停状态
      hoverStatusBar: false,    // 状态栏悬停状态
      editingIndex: -1,
      editTempContent: '',
      editingMessageIndex: null,  // 弹窗编辑模式
      // 拖拽相关
      isDragging: false,
      dragIndex: null,
      dragOverIndex: null,
       dragStartY: 0,
       _isMounted: true
    }
  },
  computed: {
    // 计算聊天背景样式
    chatBackgroundStyle() {
      const bgPath = this.chatData.appearance?.background
      if (bgPath && bgPath.trim()) {
        return {
          backgroundImage: `url('${bgPath}')`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          backgroundRepeat: 'no-repeat'
        }
      }
      return {}
    }
  },
  watch: {},
  methods: {
    // 获取消息的唯一 key（用于 TransitionGroup 动画）
    getIndexKey(index) {
      const msg = this.chatData.messages[index]
      // 使用 type + userId + isMe + 完整内容 + index 生成唯一 key
      const content = msg.content || JSON.stringify(msg.data) || ''
      return `${msg.type}-${msg.userId}-${msg.isMe}-${content}-${index}`
    },

    // 根据消息类型获取对应的组件
    getMessageComponent(type) {
      const componentMap = {
        text: 'TextMessage',
        image: 'ImageMessage',
        voice: 'PlaceholderMessage',
        redpacket: 'RedPacketMessage',
        transfer: 'TransferMessage',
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
      if (!user || !user.avatar) return '/avatars/default_friend.png'
      let avatar = user.avatar
      // 如果 avatar 已经是完整路径（以 / 开头），直接返回
      if (avatar.startsWith('/')) return avatar
      // 如果 avatar 已经包含 avatars/ 前缀，直接返回
      if (avatar.startsWith('avatars/')) return '/' + avatar
      // 否则拼接 /avatars/ 前缀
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
      const msg = this.chatData.messages[index]
      this.editTempContent = msg.content || ''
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
        try {
          if (this._isMounted) {
            this.$emit('edit-message', index, content)
          }
        } catch (err) {
          console.error('Error emitting edit-message in saveEdit:', err)
        }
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
      // 使用自定义确认对话框而不是原生 confirm()
      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 320px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">确认删除</h3>
            <p style="margin: 0 0 20px 0; color: #666; font-size: 14px;">确定要删除这条消息吗？</p>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="confirm-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer; font-size: 14px;">取消</button>
              <button id="confirm-ok" style="padding: 8px 16px; border: none; background: #ef4444; color: white; border-radius: 4px; cursor: pointer; font-size: 14px;">删除</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#confirm-cancel')
      const okBtn = dialog.querySelector('#confirm-ok')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      okBtn.onclick = () => {
        cleanup()
        this.$emit('delete-message', index)
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') {
          cleanup()
        }
      }
    },

    // ============ 标题和状态栏编辑 ============
    // 编辑聊天标题
    editTitle() {
      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 400px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">编辑聊天信息</h3>
            <div style="margin-bottom: 16px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">聊天标题：</label>
              <input id="edit-title-input" type="text" value="${this.chatData.title}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
            </div>
            <div style="margin-bottom: 16px; padding: 12px; background: #f5f5f5; border-radius: 4px;">
              <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                <input id="earpiece-mode-checkbox" type="checkbox" ${this.chatData.appearance.earpieceMode ? 'checked' : ''} />
                <span style="font-size: 14px; color: #333;">👂 听筒模式</span>
              </label>
            </div>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="title-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="title-save" style="padding: 8px 16px; border: none; background: #07c160; color: white; border-radius: 4px; cursor: pointer;">确定</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#title-cancel')
      const saveBtn = dialog.querySelector('#title-save')
      const titleInput = dialog.querySelector('#edit-title-input')
      const earpieceCheckbox = dialog.querySelector('#earpiece-mode-checkbox')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      saveBtn.onclick = () => {
        const newTitle = titleInput.value.trim()
        if (newTitle) {
          this.chatData.title = newTitle
        }
        this.store.updateAppearance({ earpieceMode: earpieceCheckbox.checked })
        cleanup()
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') cleanup()
      }
    },

    // 编辑状态栏（统一弹窗）
    editStatusBar() {
      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 400px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">编辑状态栏</h3>

            <!-- 时间 -->
            <div style="margin-bottom: 12px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">时间显示：</label>
              <input id="status-time" type="text" value="${this.chatData.appearance.phoneTime}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" placeholder="14:25" />
            </div>

            <!-- 网络类型 -->
            <div style="margin-bottom: 12px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">网络类型：</label>
              <select id="status-network" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;">
                <option value="WiFi" ${this.chatData.appearance.networkType === 'WiFi' ? 'selected' : ''}>WiFi</option>
                <option value="5G" ${this.chatData.appearance.networkType === '5G' ? 'selected' : ''}>5G</option>
                <option value="4G" ${this.chatData.appearance.networkType === '4G' ? 'selected' : ''}>4G</option>
              </select>
            </div>

            <!-- WiFi 信号（仅当网络类型为 WiFi 时显示） -->
            <div style="margin-bottom: 12px;" id="wifi-signal-group" ${this.chatData.appearance.networkType !== 'WiFi' ? 'style="display:none;"' : ''}>
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">WiFi 信号强度：</label>
              <select id="status-wifi" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;">
                <option value="3" ${this.chatData.appearance.wifiSignal === 3 ? 'selected' : ''}>满格 (3)</option>
                <option value="2" ${this.chatData.appearance.wifiSignal === 2 ? 'selected' : ''}>中 (2)</option>
                <option value="1" ${this.chatData.appearance.wifiSignal === 1 ? 'selected' : ''}>弱 (1)</option>
              </select>
            </div>

            <!-- 移动信号（仅当网络类型不为 WiFi 时显示） -->
            <div style="margin-bottom: 12px;" id="mobile-signal-group" ${this.chatData.appearance.networkType === 'WiFi' ? 'style="display:none;"' : ''}>
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">移动信号强度：</label>
              <select id="status-signal" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;">
                <option value="4" ${this.chatData.appearance.signal === 4 ? 'selected' : ''}>满格 (4)</option>
                <option value="3" ${this.chatData.appearance.signal === 3 ? 'selected' : ''}>中 (3)</option>
                <option value="2" ${this.chatData.appearance.signal === 2 ? 'selected' : ''}>弱 (2)</option>
                <option value="1" ${this.chatData.appearance.signal === 1 ? 'selected' : ''}>无 (1)</option>
              </select>
            </div>

            <!-- 电池电量 -->
            <div style="margin-bottom: 12px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">电池电量：</label>
              <input id="status-battery" type="number" value="${this.chatData.appearance.battery}" min="0" max="100" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
            </div>

            <!-- 充电状态 -->
            <div style="margin-bottom: 16px; padding: 12px; background: #f5f5f5; border-radius: 4px;">
              <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                <input id="charging-checkbox" type="checkbox" ${this.chatData.appearance.charging ? 'checked' : ''} />
                <span style="font-size: 14px; color: #333;">🔌 充电中</span>
              </label>
            </div>

            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="status-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="status-save" style="padding: 8px 16px; border: none; background: #07c160; color: white; border-radius: 4px; cursor: pointer;">确定</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#status-cancel')
      const saveBtn = dialog.querySelector('#status-save')
      const networkSelect = dialog.querySelector('#status-network')
      const wifiSignalGroup = dialog.querySelector('#wifi-signal-group')
      const mobileSignalGroup = dialog.querySelector('#mobile-signal-group')

      const cleanup = () => document.body.removeChild(dialog)

      // 网络类型切换时显示/隐藏 WiFi/移动信号选项
      networkSelect.onchange = () => {
        if (networkSelect.value === 'WiFi') {
          wifiSignalGroup.style.display = 'block'
          mobileSignalGroup.style.display = 'none'
        } else {
          wifiSignalGroup.style.display = 'none'
          mobileSignalGroup.style.display = 'block'
        }
      }

      cancelBtn.onclick = () => cleanup()

      saveBtn.onclick = () => {
        const timeInput = dialog.querySelector('#status-time')
        const wifiInput = dialog.querySelector('#status-wifi')
        const signalInput = dialog.querySelector('#status-signal')
        const batteryInput = dialog.querySelector('#status-battery')
        const chargingCheckbox = dialog.querySelector('#charging-checkbox')

        const updates = {
          phoneTime: timeInput.value,
          networkType: networkSelect.value,
          battery: parseInt(batteryInput.value) || 85,
          charging: chargingCheckbox.checked
        }

        if (networkSelect.value === 'WiFi') {
          updates.wifiSignal = parseInt(wifiInput.value)
        } else {
          updates.signal = parseInt(signalInput.value)
        }

        this.store.updateAppearance(updates)
        cleanup()
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') cleanup()
      }
    },


    // ============ 拖拽排序（仅手柄触发）============
    startDrag(event, index) {
      event.preventDefault()
      this.isDragging = true
      this.dragIndex = index
      this.dragStartY = event.clientY
      this.hoverAvatarIndex = null
      this.hoverBubbleIndex = null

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
  },
  beforeUnmount() {
    // 清理可能残留的事件监听器，防止内存泄漏
    this._isMounted = false
    document.removeEventListener('mousemove', this.onGlobalMouseMove)
    document.removeEventListener('mouseup', this.onGlobalMouseUp)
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
   控制：状态栏高度（已测试：47px→147px 会让状态栏变高，但不是聊天内容到时间的距离）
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
  position: relative;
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

/* 状态栏编辑按钮（悬浮显示在中间） */
.status-bar-actions {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  gap: 4px;
  background: white;
  padding: 4px 8px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  z-index: 100;
}

.status-bar-action-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  background: transparent;
  transition: all 0.2s;
}

.status-bar-action-btn:hover {
  background: #f0f0f0;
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
   控制：标题栏高度（已测试：增加高度会让标题栏变高，但不是聊天内容到时间的距离）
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
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.title {
  font-size: 17px;
  font-weight: 500;
  color: rgb(0, 0, 0);
}

/* 听筒模式图标 */
.earpiece-icon {
  font-size: 16px;
  cursor: pointer;
}

/* 标题栏悬停操作按钮 */
.title-actions {
  position: absolute;
  top: -28px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 4px;
  background: white;
  padding: 4px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  z-index: 100;
}

.title-action-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  background: transparent;
  transition: all 0.2s;
}

.title-action-btn:hover {
  background: #f0f0f0;
}

.title-action-btn.active {
  background: #e8f5e9;
  border-color: #07c160;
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
   控制：第一条消息距离聊天内容区域顶部的距离（标题栏下方横线到第一条消息）
   ======================================== */
.chat-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 12px 0;
  background: rgb(243, 243, 243);
}

/* ========================================
   消息列表容器
   控制：聊天内容距离顶部（状态栏/标题栏）的距离
   已测试：margin-top: 100px 会让所有聊天内容整体向下移动
   ======================================== */
.message-list {
  display: flex;
  flex-direction: column;
  margin-top: 0;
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

/* 通知消息
   控制：时间提示距离上下聊天消息的距离
   已测试：padding/margin: 8px→108px 会让距离明显变大
   修改：改为 4px（原来 8px 的一半）
   */
.notice-message-wrapper {
  position: relative;
  text-align: center;
  padding: 4px 0;
  margin: 4px 0;
  width: 100%;
}

.notice-message-wrapper:hover .notice-message {
  opacity: 0.8;
}

.notice-message {
  display: inline-block;
}

.notice-message span {
  color: rgb(130, 130, 130);
  font-size: 13px;
}

.notice-actions {
  position: absolute;
  top: -8px;
  right: 50%;
  transform: translateX(50%);
  display: flex;
  gap: 4px;
  background: white;
  padding: 4px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  z-index: 10000;
  pointer-events: auto;
}

/* 头像 - 图片 */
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
  object-fit: cover;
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
  position: relative;
}

.image-content .message-image {
  max-width: 200px;
  max-height: 300px;
  border-radius: 8px;
  cursor: pointer;
  object-fit: cover;
  transition: opacity 0.2s;
}

.image-content .message-image:hover {
  opacity: 0.9;
}

.image-loading,
.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 200px;
  height: 150px;
  background: #f5f5f5;
  border-radius: 8px;
  gap: 8px;
}

.loading-spinner {
  font-size: 24px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.loading-text,
.error-text {
  font-size: 12px;
  color: #999;
}

.error-icon {
  font-size: 24px;
}

.image-name {
  font-size: 12px;
  color: rgb(130, 130, 130);
  text-align: center;
}

/* 图片预览模态框 */
.image-preview-modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  cursor: zoom-out;
}

.preview-content {
  position: relative;
  max-width: 90vw;
  max-height: 90vh;
}

.preview-content img {
  max-width: 100%;
  max-height: 90vh;
  object-fit: contain;
  border-radius: 4px;
}

.preview-close {
  position: absolute;
  top: -40px;
  right: 0;
  background: none;
  border: none;
  color: white;
  font-size: 24px;
  cursor: pointer;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.preview-close:hover {
  opacity: 0.8;
}

/* 占位消息 */
.placeholder-content {
  font-size: 14px;
  color: rgb(130, 130, 130);
  font-style: italic;
}

/* 红包消息 */
.redpacket-content {
  width: 200px;
  background: linear-gradient(135deg, #fa9d3b 0%, #e75a4d 100%);
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.redpacket-content:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(231, 90, 77, 0.3);
}

.redpacket-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 12px 8px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.redpacket-icon {
  font-size: 24px;
  line-height: 1;
}

.redpacket-label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  font-weight: 500;
}

.redpacket-body {
  padding: 10px 12px;
  min-height: 40px;
}

.redpacket-remark {
  color: rgba(255, 255, 255, 0.85);
  font-size: 13px;
  line-height: 1.4;
}

.redpacket-footer {
  background: rgba(0, 0, 0, 0.1);
  padding: 8px 12px;
  display: flex;
  align-items: center;
}

.redpacket-amount {
  color: #fef3c7;
  font-size: 15px;
  font-weight: 600;
}

/* 转账消息 */
.transfer-content {
  width: 200px;
  background: linear-gradient(135deg, #07c160 0%, #06ad56 100%);
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.transfer-content:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(7, 193, 96, 0.3);
}

.transfer-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: rgba(0, 0, 0, 0.1);
}

.transfer-icon {
  color: rgba(255, 255, 255, 0.95);
  display: flex;
  align-items: center;
  justify-content: center;
}

.transfer-label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 13px;
  font-weight: 500;
}

.transfer-body {
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.transfer-amount {
  color: white;
  font-size: 22px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.transfer-remark {
  color: rgba(255, 255, 255, 0.75);
  font-size: 12px;
}

/* 通知消息 */
.notice-text {
  background: rgba(0, 0, 0, 0.1);
  color: rgb(130, 130, 130);
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 13px;
}

/* 通知消息编辑模式 */
.notice-message .edit-notice-textarea {
  width: 200px;
  min-height: 60px;
  padding: 8px;
  border: 2px solid rgb(7, 193, 96);
  border-radius: 4px;
  font-size: 13px;
  font-family: inherit;
  resize: vertical;
  outline: none;
  text-align: center;
}

.notice-message .edit-actions {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-top: 8px;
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
  z-index: 10000;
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
  cursor: pointer !important;
  font-size: 14px;
  background: transparent;
  z-index: 1000;
  pointer-events: auto !important;
  position: relative;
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
