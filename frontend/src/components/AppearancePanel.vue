<template>
  <section class="appearance-panel">
    <h3>外观设置</h3>
    
    <div class="form-group">
      <label>界面风格</label>
      <select v-model="localChatData.style">
        <option value="android">Android</option>
        <option value="windows">Windows</option>
      </select>
    </div>
    
    <div class="form-group">
      <label>聊天标题</label>
      <input type="text" v-model="localChatData.title" placeholder="输入聊天标题" />
    </div>
    
    <div class="form-group">
      <label>聊天类型</label>
      <select v-model="localChatData.chatType">
        <option value="private">私聊</option>
        <option value="group">群聊</option>
      </select>
    </div>

    <h4>状态栏设置</h4>
    
    <div class="form-group">
      <label>手机时间</label>
      <input type="text" v-model="localChatData.appearance.phoneTime" placeholder="14:25" />
    </div>
    
    <div class="form-group">
      <label>信号强度 (1-4)</label>
      <input type="number" v-model.number="localChatData.appearance.signal" min="1" max="4" />
    </div>
    
    <div class="form-group">
      <label>网络类型</label>
      <select v-model="localChatData.appearance.networkType">
        <option value="WiFi">WiFi</option>
        <option value="5G">5G</option>
        <option value="4G">4G</option>
        <option value="3G">3G</option>
      </select>
    </div>
    
    <div class="form-group">
      <label>WiFi 信号 (1-3)</label>
      <input type="number" v-model.number="localChatData.appearance.wifiSignal" min="1" max="3" />
    </div>
    
    <div class="form-group">
      <label>电池电量 (0-100)</label>
      <input type="range" v-model.number="localChatData.appearance.battery" min="0" max="100" />
      <span class="value-display">{{ localChatData.appearance.battery }}%</span>
    </div>
    
    <div class="form-group checkbox-group">
      <label>
        <input type="checkbox" v-model="localChatData.appearance.charging" />
        充电中
      </label>
    </div>
    
    <div class="form-group checkbox-group">
      <label>
        <input type="checkbox" v-model="localChatData.appearance.earpieceMode" />
        听筒模式
      </label>
    </div>
    
    <div class="form-group checkbox-group">
      <label>
        <input type="checkbox" v-model="localChatData.appearance.voiceMode" />
        语音模式
      </label>
    </div>
    
    <div class="form-group">
      <label>未读消息数</label>
      <input type="number" v-model.number="localChatData.appearance.unreadCount" min="0" />
    </div>
    
    <div class="form-group">
      <label>聊天背景图片</label>
      <input type="text" v-model="localChatData.appearance.background" placeholder="图片路径（可选）" />
    </div>
  </section>
</template>

<script>
import { useChatStore } from '../stores/chatStore'
import { storeToRefs } from 'pinia'

export default {
  name: 'AppearancePanel',
  setup() {
    const store = useChatStore()
    const { chatData } = storeToRefs(store)
    
    return {
      localChatData: chatData
    }
  }
}
</script>

<style scoped>
.appearance-panel h3 {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

.appearance-panel h4 {
  font-size: 13px;
  color: #888;
  margin: 16px 0 8px 0;
  padding-bottom: 4px;
  border-bottom: 1px dashed #e0e0e0;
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
.form-group select {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
}

.form-group input[type="range"] {
  width: 100%;
}

.value-display {
  font-size: 12px;
  color: #07c160;
  font-weight: bold;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 13px;
  color: #333;
}
</style>
