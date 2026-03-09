<template>
  <section class="resource-panel">
    <h3>资源库</h3>

    <!-- 头像库 -->
    <div class="resource-section">
      <h4>
        头像库
        <button @click="$emit('upload-avatar')" class="btn-text btn-sm">上传</button>
      </h4>
      <div class="avatar-grid">
        <div
          v-for="avatar in avatars"
          :key="avatar.filename"
          class="avatar-item"
          @click="$emit('select-avatar', avatar.filename)"
          :title="avatar.company || avatar.filename"
        >
          <img :src="avatar.url" loading="lazy" />
          <span v-if="avatar.company" class="company-tag">{{ avatar.company }}</span>
        </div>
      </div>
      <div v-if="avatars.length === 0" class="empty-hint">
        暂无头像，点击"上传"添加
      </div>
    </div>

    <!-- 表情包库 -->
    <div class="resource-section">
      <h4>
        表情包
        <button @click="$emit('upload-emoticon')" class="btn-text btn-sm">上传</button>
      </h4>
      <div class="emoticon-grid">
        <div
          v-for="emoticon in emoticons"
          :key="emoticon.filename"
          class="emoticon-item"
          @click="$emit('select-emoticon', emoticon.name)"
          :title="emoticon.name"
        >
          <img :src="emoticon.url" loading="lazy" />
        </div>
      </div>
      <div v-if="emoticons.length === 0" class="empty-hint">
        暂无表情包，点击"上传"添加
      </div>
    </div>

    <!-- 快速操作 -->
    <div class="quick-actions">
      <h4>快速操作</h4>
      <button @click="$emit('open-folder', 'avatars')" class="btn-secondary btn-sm full-width">
        📁 打开头像文件夹
      </button>
      <button @click="$emit('open-folder', 'emoticons')" class="btn-secondary btn-sm full-width">
        📁 打开表情包文件夹
      </button>
    </div>
  </section>
</template>

<script>
import { useChatStore } from '../stores/chatStore'
import { storeToRefs } from 'pinia'

export default {
  name: 'ResourcePanel',
  emits: ['select-avatar', 'select-emoticon', 'upload-avatar', 'upload-emoticon', 'open-folder'],
  setup() {
    const store = useChatStore()
    const { avatars, emoticons } = storeToRefs(store)
    return {
      avatars,
      emoticons
    }
  }
}
</script>

<style scoped>
.resource-panel h3 {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

.resource-section {
  margin-bottom: 16px;
}

.resource-section h4 {
  font-size: 13px;
  color: #888;
  margin-bottom: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.btn-text {
  background: none;
  border: 1px solid #07c160;
  color: #07c160;
  padding: 2px 8px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 11px;
}

.btn-text:hover {
  background: #07c160;
  color: white;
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
  transition: all 0.2s;
  position: relative;
}

.avatar-item:hover,
.emoticon-item:hover {
  border-color: #07c160;
  transform: scale(1.05);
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

.company-tag {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(255, 140, 0, 0.9);
  color: white;
  font-size: 9px;
  padding: 2px 4px;
  text-align: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-hint {
  font-size: 12px;
  color: #999;
  text-align: center;
  padding: 16px;
  background: #f9f9f9;
  border-radius: 4px;
}

.quick-actions {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e0e0e0;
}

.quick-actions h4 {
  font-size: 13px;
  color: #888;
  margin-bottom: 8px;
}

.full-width {
  width: 100%;
  margin-bottom: 8px;
}

.btn-secondary {
  background: #e0e0e0;
  color: #333;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  padding: 6px 12px;
}

.btn-sm {
  padding: 2px 6px;
  font-size: 11px;
}
</style>
