<template>
  <div class="wechat-chat android-dark">
    <!-- 状态栏 -->
    <div class="status-bar">
      <div class="status-bar-left">
        <span class="time">14:35</span>
      </div>
      <div class="status-bar-right">
        <span class="wifi-icon"></span>
        <span class="battery">
          <span class="battery-icon" :class="{ charging: isCharging }">
            <span class="battery-level" :style="{ width: batteryLevel + '%' }"></span>
          </span>
        </span>
      </div>
    </div>

    <!-- 标题栏 -->
    <div class="title-bar">
      <div class="title-bar-left">
        <button class="back-btn">
          <span class="back-arrow">‹</span>
        </button>
        <span class="title">消息</span>
      </div>
      <div class="title-bar-right">
        <button class="more-btn">
          <span class="more-dots">···</span>
        </button>
      </div>
    </div>

    <!-- 聊天内容区域 -->
    <div class="chat-content">
      <div class="message-list">
        <div class="message-item">
          <div class="message-avatar">
            <img src="/avatars/girl_pink.png" alt="avatar" />
          </div>
          <div class="message-bubble-wrapper">
            <div class="message-bubble">
              <div class="text-content">在干嘛呢</div>
            </div>
          </div>
        </div>

        <div class="message-item message-me">
          <div class="message-avatar">
            <img src="/avatars/boy_blue.png" alt="avatar" />
          </div>
          <div class="message-bubble-wrapper">
            <div class="message-bubble">
              <div class="text-content">在写代码啊</div>
            </div>
          </div>
        </div>

        <div class="message-item">
          <div class="message-avatar">
            <img src="/avatars/girl_pink.png" alt="avatar" />
          </div>
          <div class="message-bubble-wrapper">
            <div class="message-bubble">
              <div class="text-content">真勤快呀</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部输入区 -->
    <div class="chat-footer">
      <button class="tool-btn emoticon-btn">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
          <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm3.5-9c.83 0 1.5-.67 1.5-1.5S16.33 8 15.5 8 14 8.67 14 9.5s.67 1.5 1.5 1.5zm-7 0c.83 0 1.5-.67 1.5-1.5S9.33 8 8.5 8 7 8.67 7 9.5 7.67 11 8.5 11zm3.5 6.5c2.33 0 4.31-1.46 5.11-3.5H6.89c.8 2.04 2.78 3.5 5.11 3.5z"/>
        </svg>
      </button>
      <div class="chat-input">
        <input type="text" placeholder="发送" />
      </div>
      <button class="tool-btn add-btn">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
          <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'MobileChatUI',
  data() {
    return {
      batteryLevel: 80,
      isCharging: false
    }
  }
}
</script>

<style scoped>
.wechat-chat {
  width: 375px;
  height: 667px;
  display: flex;
  flex-direction: column;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  font-size: 15px;
  background: #fff;
  overflow: hidden;
}

.status-bar {
  height: 24px;
  background: #3b3b3b;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 8px 0 16px;
  color: #fff;
  font-size: 12px;
  flex-shrink: 0;
}

.status-bar-left,
.status-bar-right {
  display: flex;
  align-items: center;
  gap: 6px;
}

.time {
  font-size: 11px;
}

.wifi-icon {
  width: 16px;
  height: 12px;
  position: relative;
}

.wifi-icon::before {
  content: '';
  position: absolute;
  bottom: 0;
  left: 3px;
  width: 10px;
  height: 5px;
  border-left: 2px solid #fff;
  border-top: 2px solid #fff;
  border-radius: 5px 5px 0 0;
  transform: rotate(-45deg);
}

.wifi-icon::after {
  content: '';
  position: absolute;
  bottom: 2px;
  left: 6px;
  width: 4px;
  height: 4px;
  background: #fff;
  border-radius: 50%;
}

.battery {
  display: flex;
  align-items: center;
}

.battery-icon {
  width: 22px;
  height: 10px;
  border: 1px solid #fff;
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
  height: 4px;
  background: #fff;
  border-radius: 0 1px 1px 0;
}

.battery-level {
  height: 100%;
  background: #fff;
  border-radius: 1px;
}

.title-bar {
  height: 44px;
  background: #3b3b3b;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  flex-shrink: 0;
}

.title-bar-left {
  display: flex;
  align-items: center;
  gap: 2px;
  flex: 1;
}

.title-bar-right {
  flex: 1;
  display: flex;
  justify-content: flex-end;
}

.title {
  color: #fff;
  font-size: 15px;
}

.back-btn,
.more-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-arrow {
  font-size: 22px;
  font-weight: bold;
  line-height: 1;
}

.more-dots {
  font-size: 18px;
  letter-spacing: -2px;
}

.chat-content {
  flex: 1;
  overflow-y: auto;
  background: #e5e5e5;
  padding: 12px 10px;
}

.message-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.message-item.message-me {
  flex-direction: row-reverse;
}

.message-avatar img {
  width: 36px;
  height: 36px;
  border-radius: 4px;
  object-fit: cover;
}

.message-bubble-wrapper {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message-bubble {
  padding: 9px 12px;
  border-radius: 6px;
  position: relative;
  word-break: break-word;
  display: inline-block;
}

.message-item:not(.message-me) .message-bubble {
  background: #fff;
}

.message-item.message-me .message-bubble {
  background: #95ec69;
}

.text-content {
  font-size: 14px;
  line-height: 1.5;
  color: #000;
}

.chat-footer {
  background: #3b3b3b;
  display: flex;
  align-items: center;
  padding: 8px 10px;
  gap: 8px;
  min-height: 50px;
  flex-shrink: 0;
}

.tool-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 6px;
  color: #fff;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
}

.chat-input input {
  width: 100%;
  padding: 7px 12px;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  background: #5a5a5a;
  color: #fff;
  outline: none;
}

.chat-input input::placeholder {
  color: #aaa;
  text-align: center;
}
</style>
