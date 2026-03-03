<template>
  <div class="wechat-chat" :class="chatData.style">
    <!-- 状态栏 -->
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
          <span class="battery-icon" :class="{ charging: chatData.appearance.charging }">
            <span class="battery-level" :style="{ height: chatData.appearance.battery + '%' }"></span>
          </span>
          <span class="battery-percent">{{ chatData.appearance.battery }}%</span>
        </span>
      </div>
    </div>

    <!-- 标题栏 -->
    <div class="title-bar">
      <div class="title-bar-left">
        <button class="back-btn">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z"/>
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
            <circle cx="12" cy="5" r="2"/>
            <circle cx="12" cy="12" r="2"/>
            <circle cx="12" cy="19" r="2"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- 聊天内容区域 -->
    <div class="chat-content" :style="{ backgroundImage: chatData.appearance.background ? `url(${chatData.appearance.background})` : 'none' }">
      <div class="message-list">
        <div
          v-for="(msg, index) in chatData.messages"
          :key="index"
          class="message-item"
          :class="{ 'message-me': isMe(msg.userId) }"
        >
          <!-- 通知消息 -->
          <div v-if="msg.type === 'notice'" class="notice-message">
            <span>{{ msg.content }}</span>
          </div>

          <!-- 其他消息类型 -->
          <template v-else>
            <!-- 头像 -->
            <div class="message-avatar">
              <img :src="getUserAvatar(msg.userId)" />
              <span v-if="isEnterpriseUser(msg.userId)" class="enterprise-badge">企</span>
            </div>

            <!-- 消息气泡 -->
            <div class="message-bubble-wrapper">
              <!-- 群聊显示昵称 -->
              <div v-if="chatData.chatType === 'group'" class="message-sender">
                {{ getUserName(msg.userId) }}
              </div>

              <!-- 消息气泡内容 -->
              <div class="message-bubble" :class="getBubbleClass(msg.type)">
                <!-- 文字消息 -->
                <div v-if="msg.type === 'text'" class="text-content">
                  {{ msg.content }}
                </div>

                <!-- 图片消息 -->
                <div v-if="msg.type === 'image'" class="image-content">
                  <img :src="getImageUrl(msg.file)" />
                </div>

                <!-- 表情消息 -->
                <div v-if="msg.type === 'emotion'" class="emotion-content">
                  <img :src="getEmoticonUrl(msg.content)" />
                </div>

                <!-- 语音消息 -->
                <div v-if="msg.type === 'voice'" class="voice-content">
                  <span class="voice-icon">🔊</span>
                  <span class="voice-duration">{{ msg.duration }}"</span>
                </div>

                <!-- 红包消息 -->
                <div v-if="msg.type === 'redpacket'" class="redpacket-content">
                  <div class="redpacket-icon">🧧</div>
                  <div class="redpacket-text">
                    <div class="redpacket-title">
                      <span v-if="msg.isGot">已领取</span>
                      <span v-else>{{ getUserName(msg.userId) }}的红包</span>
                    </div>
                    <div class="redpacket-amount">￥{{ msg.amount }}</div>
                  </div>
                </div>

                <!-- 转账消息 -->
                <div v-if="msg.type === 'transfer'" class="transfer-content">
                  <div class="transfer-icon">💰</div>
                  <div class="transfer-text">
                    <div class="transfer-title">
                      <span v-if="msg.isGot">已领取</span>
                      <span v-else>{{ getUserName(msg.userId) }}的转账</span>
                    </div>
                    <div class="transfer-amount">￥{{ msg.amount }}</div>
                  </div>
                </div>

                <!-- 文件消息 -->
                <div v-if="msg.type === 'file'" class="file-content">
                  <div class="file-icon">📄</div>
                  <div class="file-info">
                    <div class="file-name">{{ msg.fileName }}</div>
                    <div class="file-size">{{ msg.fileSize }}</div>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 底部输入区 -->
    <div class="chat-footer">
      <div class="footer-tools">
        <button class="tool-btn voice-btn" title="语音通话">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2C10.9 2 10 2.9 10 4v6c0 1.1.9 2 2 2s2-.9 2-2V4c0-1.1-.9-2-2-2zm5 8c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-5.08c3.39-.49 6-3.39 6-6.92h-2z"/>
          </svg>
        </button>
        <button class="tool-btn video-btn" title="视频通话">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M17 10.5V7c0-.55-.45-1-1-1H4c-.55 0-1 .45-1 1v10c0 .55.45 1 1 1h12c.55 0 1-.45 1-1v-3.5l4 4v-11l-4 4z"/>
          </svg>
        </button>
      </div>
      <div class="chat-input">
        <input type="text" placeholder="发消息..." />
      </div>
      <div class="footer-actions">
        <button class="tool-btn emoticon-btn" title="表情">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm3.5-9c.83 0 1.5-.67 1.5-1.5S16.33 8 15.5 8 14 8.67 14 9.5s.67 1.5 1.5 1.5zm-7 0c.83 0 1.5-.67 1.5-1.5S9.33 8 8.5 8 7 8.67 7 9.5 7.67 11 8.5 11zm3.5 6.5c2.33 0 4.31-1.46 5.11-3.5H6.89c.8 2.04 2.78 3.5 5.11 3.5z"/>
          </svg>
        </button>
        <button class="tool-btn file-btn" title="文件">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z"/>
          </svg>
        </button>
        <button class="tool-btn screenshot-btn" title="截图">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
          </svg>
        </button>
      </div>
      <button class="send-btn">发送</button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'WechatChatRenderer',
  props: {
    chatData: {
      type: Object,
      required: true
    }
  },
  methods: {
    isMe(userId) {
      const user = this.chatData.users.find(u => u.id === userId)
      return user?.isMe || false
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
    getEnterpriseName(userId) {
      const user = this.getUser(userId)
      return user?.company || ''
    },
    getImageUrl(filename) {
      return `/images/${filename}`
    },
    getEmoticonUrl(name) {
      return `/emoticons/${name}.gif`
    },
    getBubbleClass(type) {
      return `${type}-bubble`
    }
  }
}
</script>

<style scoped>
.wechat-chat {
  width: 375px;
  height: 667px;
  background: #f5f5f5;
  display: flex;
  flex-direction: column;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: 15px;
}

/* 状态栏 */
.status-bar {
  height: 44px;
  background: #ededed;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  font-size: 14px;
}

.status-bar-left,
.status-bar-right {
  display: flex;
  align-items: center;
  gap: 6px;
}

.time {
  font-weight: 500;
}

.signal-bar {
  display: inline-block;
  width: 3px;
  background: #b0b0b0;
  margin-right: 1px;
}

.signal-bar.active {
  background: #000;
}

.signal-bar:nth-child(1) { height: 4px; }
.signal-bar:nth-child(2) { height: 6px; }
.signal-bar:nth-child(3) { height: 8px; }
.signal-bar:nth-child(4) { height: 10px; }

.wifi-bar {
  display: inline-block;
  width: 4px;
  background: #b0b0b0;
  margin-right: 2px;
  border-radius: 1px 1px 0 0;
}

.wifi-bar.active {
  background: #000;
}

.wifi-bar:nth-child(1) { height: 4px; }
.wifi-bar:nth-child(2) { height: 6px; }
.wifi-bar:nth-child(3) { height: 8px; }

.battery {
  display: flex;
  align-items: center;
  gap: 4px;
}

.battery-icon {
  width: 24px;
  height: 12px;
  border: 1px solid #666;
  border-radius: 2px;
  position: relative;
  display: flex;
  align-items: center;
  padding: 1px;
}

.battery-icon::after {
  content: '';
  position: absolute;
  right: -3px;
  top: 50%;
  transform: translateY(-50%);
  width: 2px;
  height: 6px;
  background: #666;
  border-radius: 0 2px 2px 0;
}

.battery-icon.charging::after {
  background: #07c160;
}

.battery-level {
  height: 100%;
  background: #666;
  border-radius: 1px;
}

.battery-icon.charging .battery-level {
  background: #07c160;
}

.battery-percent {
  font-size: 12px;
}

.network {
  font-size: 12px;
}

/* 标题栏 */
.title-bar {
  height: 50px;
  background: #ebebeb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  border-bottom: 1px solid #d6d6d6;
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
  font-size: 14px;
  color: #000;
  font-weight: 500;
}

.unread {
  position: absolute;
  top: -4px;
  right: -20px;
  background: #ff4d4f;
  color: white;
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 10px;
  min-width: 16px;
  text-align: center;
}

.back-btn,
.more-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  color: #000;
}

/* 聊天内容区域 */
.chat-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background-size: cover;
}

.message-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 8px 0;
}

.message-item.message-me {
  flex-direction: row-reverse;
}

.message-item.message-me .message-bubble-wrapper {
  align-items: flex-end;
}

/* 通知消息 */
.notice-message {
  text-align: center;
  padding: 8px 0;
  margin: 8px 0;
}

.notice-message span {
  background: rgba(0, 0, 0, 0.3);
  color: rgba(255, 255, 255, 0.65);
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 12px;
}

/* 头像 */
.message-avatar {
  position: relative;
  flex-shrink: 0;
}

.message-avatar img {
  width: 36px;
  height: 36px;
  border-radius: 4px;
  object-fit: cover;
  cursor: pointer;
}

.enterprise-badge {
  position: absolute;
  bottom: -2px;
  right: -2px;
  background: #ff6a00;
  color: white;
  font-size: 8px;
  padding: 1px 3px;
  border-radius: 2px;
}

/* 消息气泡 */
.message-bubble-wrapper {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message-sender {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.message-bubble {
  padding: 9px 12px;
  border-radius: 4px;
  position: relative;
  word-break: break-word;
  display: inline-block;
}

.message-item:not(.message-me) .message-bubble {
  background: #fff;
}

.message-item:not(.message-me) .message-bubble::before {
  display: none;
}

.message-item.message-me .message-bubble {
  background: #95ec69;
}

.message-item.message-me .message-bubble::after {
  display: none;
}

/* 文字消息 */
.text-content {
  font-size: 14px;
  line-height: 1.6;
  color: #000;
}

/* 图片消息 */
.image-content img {
  max-width: 200px;
  max-height: 200px;
  border-radius: 6px;
}

/* 表情消息 */
.emotion-content img {
  width: 100px;
  height: 100px;
}

/* 语音消息 */
.voice-content {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 100px;
}

.voice-icon {
  font-size: 20px;
}

.voice-duration {
  font-size: 14px;
}

/* 红包消息 */
.redpacket-content,
.transfer-content {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 200px;
}

.redpacket-icon,
.transfer-icon {
  font-size: 36px;
}

.redpacket-text,
.transfer-text {
  flex: 1;
}

.redpacket-title,
.transfer-title {
  font-size: 14px;
  color: #fff;
  margin-bottom: 4px;
}

.redpacket-amount,
.transfer-amount {
  font-size: 18px;
  color: #fff;
  font-weight: 500;
}

/* 文件消息 */
.file-content {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 200px;
}

.file-icon {
  font-size: 32px;
}

.file-info {
  flex: 1;
}

.file-name {
  font-size: 14px;
  color: #333;
  margin-bottom: 2px;
}

.file-size {
  font-size: 12px;
  color: #999;
}

/* 底部输入区 */
.chat-footer {
  background: #f7f7f7;
  border-top: 1px solid #e0e0e0;
  display: flex;
  align-items: center;
  padding: 10px 12px;
  gap: 8px;
  min-height: 70px;
}

.footer-tools,
.footer-actions {
  display: flex;
  gap: 4px;
}

.tool-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 6px;
  color: #666;
  border-radius: 4px;
  transition: background 0.2s;
}

.tool-btn:hover {
  background: #e6e6e6;
}

.chat-input {
  flex: 1;
}

.chat-input input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #dcdcdc;
  border-radius: 4px;
  font-size: 14px;
  background: #fff;
  outline: none;
}

.chat-input input:focus {
  border-color: #07c160;
}

.send-btn {
  padding: 8px 20px;
  background: #e9e9e9;
  border: none;
  border-radius: 4px;
  color: #333;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}

.send-btn:hover {
  background: #d0d0d0;
}

/* Windows 风格 */
.wechat-chat.windows {
  width: 600px;
  height: 500px;
}

.wechat-chat.windows .status-bar {
  display: none;
}

.wechat-chat.windows .title-bar {
  background: #ebebeb;
  border-bottom: 1px solid #d6d6d6;
  height: 50px;
}

.wechat-chat.windows .back-btn,
.wechat-chat.windows .more-btn {
  color: #000;
}

.wechat-chat.windows .chat-footer {
  background: #f7f7f7;
  border-top: 1px solid #e0e0e0;
}

.wechat-chat.windows .send-btn:hover {
  background: #d0d0d0;
}

/* Windows 风格 - 消息气泡优化 */
.wechat-chat.windows .message-bubble {
  border-radius: 4px;
  padding: 10px 12px;
  border: none;
}

.wechat-chat.windows .message-item:not(.message-me) .message-bubble {
  background: #fff;
  border: none;
}

.wechat-chat.windows .message-item:not(.message-me) .message-bubble::before {
  display: none;
}

.wechat-chat.windows .message-item.message-me .message-bubble {
  background: #95ec69;
}

.wechat-chat.windows .message-item.message-me .message-bubble::after {
  display: none;
}

.wechat-chat.windows .message-avatar img {
  border-radius: 4px;
  width: 36px;
  height: 36px;
}

.wechat-chat.windows .message-item {
  gap: 12px;
  padding: 10px 0;
}

.wechat-chat.windows .notice-message span {
  background: rgba(0, 0, 0, 0.3);
  color: rgba(255, 255, 255, 0.65);
  font-size: 12px;
  padding: 3px 10px;
}

/* Windows 风格 - 输入框 */
.wechat-chat.windows .chat-input input {
  background: #fff;
  border: 1px solid #dcdcdc;
  border-radius: 4px;
}
</style>
