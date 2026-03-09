<template>
  <div class="appearance-settings-panel">
    <!-- 界面风格 -->
    <section class="settings-section">
      <h3 class="section-title">📱 界面风格</h3>
      <div class="form-group">
        <select v-model="chatData.style" class="form-select" disabled>
          <option value="android">Android 风格</option>
        </select>
      </div>
    </section>

    <!-- 聊天设置 -->
    <section class="settings-section">
      <h3 class="section-title">💬 聊天设置</h3>
      <div class="form-group">
        <label>聊天标题</label>
        <input type="text" v-model="chatData.title" placeholder="输入聊天标题" class="form-input" />
      </div>
      <div class="form-group">
        <label>聊天类型</label>
        <select v-model="chatData.chatType" class="form-select" disabled>
          <option value="private">私聊</option>
        </select>
      </div>
      <div class="form-group">
        <label>聊天背景</label>
        <input type="text" v-model="chatData.appearance.background" placeholder="图片路径（可选）" class="form-input" />
      </div>
    </section>

    <!-- 状态栏 -->
    <section class="settings-section">
      <h3 class="section-title">📶 状态栏</h3>
      <div class="form-group">
        <label>手机时间</label>
        <input type="text" v-model="chatData.appearance.phoneTime" placeholder="14:25" class="form-input" />
      </div>
      <div class="form-group">
        <label>网络类型</label>
        <select v-model="chatData.appearance.networkType" class="form-select">
          <option value="WiFi">WiFi</option>
          <option value="5G">5G</option>
          <option value="4G">4G</option>
          <option value="3G">3G</option>
        </select>
      </div>
      <div class="form-group" v-if="chatData.appearance.networkType !== 'WiFi'">
        <label>信号强度 (1-4)</label>
        <input type="range" v-model.number="chatData.appearance.signal" min="1" max="4" class="form-range" />
        <div class="range-value">{{ chatData.appearance.signal }}格</div>
      </div>
      <div class="form-group" v-if="chatData.appearance.networkType === 'WiFi'">
        <label>WiFi 信号 (1-3)</label>
        <input type="range" v-model.number="chatData.appearance.wifiSignal" min="1" max="3" class="form-range" />
        <div class="range-value">{{ chatData.appearance.wifiSignal }}格</div>
      </div>
    </section>

    <!-- 电池 -->
    <section class="settings-section">
      <h3 class="section-title">🔋 电池</h3>
      <div class="form-group">
        <label>电量 (0-100)</label>
        <input type="range" v-model.number="chatData.appearance.battery" min="0" max="100" class="form-range" />
        <div class="range-value">{{ chatData.appearance.battery }}%</div>
      </div>
      <div class="checkbox-group">
        <label class="checkbox-label">
          <input type="checkbox" v-model="chatData.appearance.charging" />
          充电中
        </label>
      </div>
    </section>

    <!-- 其他设置 -->
    <section class="settings-section">
      <h3 class="section-title">⚙️ 其他</h3>
      <div class="checkbox-group">
        <label class="checkbox-label">
          <input type="checkbox" v-model="chatData.appearance.earpieceMode" />
          听筒模式
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="chatData.appearance.voiceMode" />
          语音模式
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="chatData.appearance.unreadCount" />
          未读消息
        </label>
      </div>
      <div class="form-group" v-if="chatData.appearance.unreadCount">
        <label>未读消息数</label>
        <input type="number" v-model.number="chatData.appearance.unreadCount" min="0" class="form-input" />
      </div>
    </section>
  </div>
</template>

<script>
import { useChatStore } from '../stores/chatStore'
import { storeToRefs } from 'pinia'

export default {
  name: 'AppearanceSettingsPanel',
  setup() {
    const store = useChatStore()
    const { chatData } = storeToRefs(store)
    return {
      chatData
    }
  }
}
</script>

<style scoped>
.appearance-settings-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.settings-section {
  border-bottom: 1px solid #e0e0e0;
  padding-bottom: 12px;
}

.settings-section:last-child {
  border-bottom: none;
}

.section-title {
  font-size: 13px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
}

.form-group {
  margin-bottom: 10px;
}

.form-group label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.form-input,
.form-select {
  width: 100%;
  padding: 6px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
}

.form-range {
  width: 100%;
}

.range-value {
  font-size: 12px;
  color: #07c160;
  font-weight: bold;
  margin-top: 4px;
}

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 12px;
  color: #333;
}
</style>
