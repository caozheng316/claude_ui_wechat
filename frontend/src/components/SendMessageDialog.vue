<template>
  <div class="send-message-dialog" @click.self="close">
    <div class="dialog-content">
      <h3 class="dialog-title">发送消息 - {{ character.nickname }}</h3>

      <!-- 消息类型标签（底部） -->
      <div class="message-types">
        <span
          v-for="type in messageTypesList"
          :key="type.key"
          class="type-tag"
          :class="{
            'active': selectedType === type.key,
            'disabled': !type.enabled
          }"
          @click="selectType(type.key)"
        >
          {{ type.icon }} {{ type.label }}
        </span>
      </div>

      <!-- 左右位置选择 -->
      <div class="position-selector">
        <label class="position-option">
          <input type="radio" v-model="isRight" :value="false" />
          <span>⬅️ 左侧（对方）</span>
        </label>
        <label class="position-option">
          <input type="radio" v-model="isRight" :value="true" />
          <span>➡️ 右侧（我）</span>
        </label>
      </div>

      <!-- 文字消息编辑区 -->
      <div class="editor-area">
        <!-- 文字消息 -->
        <textarea
          v-if="selectedType === 'text'"
          v-model="textContent"
          placeholder="请输入消息内容..."
          rows="6"
          autofocus
        ></textarea>

        <!-- 图片消息 -->
        <div v-else-if="selectedType === 'image'" class="image-upload-area">
          <div v-if="!imageFile" class="upload-placeholder" @click="selectImage">
            <span class="upload-icon">📷</span>
            <span class="upload-text">点击选择图片</span>
            <span class="upload-hint">支持 JPG、PNG 格式</span>
          </div>
          <div v-else class="image-preview">
            <img :src="imagePreview" alt="预览" />
            <button class="remove-image" @click="removeImage">✕</button>
          </div>
          <input
            ref="imageInput"
            type="file"
            accept="image/jpeg,image/png"
            style="display: none"
            @change="handleImageSelect"
          />
        </div>

        <!-- 红包消息 -->
        <div v-else-if="selectedType === 'redpacket'" class="redpacket-editor">
          <div class="input-group">
            <label>金额：</label>
            <input
              type="number"
              v-model.number="redpacketAmount"
              placeholder="0.00"
              step="0.01"
              min="0"
            />
          </div>
          <div class="input-group">
            <label>备注：</label>
            <input
              type="text"
              v-model="redpacketRemark"
              placeholder="恭喜发财，大吉大利"
            />
          </div>
        </div>

        <!-- 转账消息 -->
        <div v-else-if="selectedType === 'transfer'" class="transfer-editor">
          <div class="input-group">
            <label>金额：</label>
            <input
              type="number"
              v-model.number="transferAmount"
              placeholder="0.00"
              step="0.01"
              min="0"
            />
          </div>
          <div class="input-group">
            <label>备注：</label>
            <input
              type="text"
              v-model="transferRemark"
              placeholder="转账"
            />
          </div>
        </div>

        <!-- 其他类型占位（预留） -->
        <div v-else class="placeholder-hint">
          {{ messageTypesList.find(t => t.key === selectedType)?.label }}消息类型开发中...
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="dialog-actions">
        <button @click="close" class="btn-cancel">取消</button>
        <button @click="send" class="btn-send" :disabled="!canSend">发送</button>
      </div>
    </div>
  </div>
</template>

<script>
import { messageTypes, createMessage } from '../messageTypes'

export default {
  name: 'SendMessageDialog',
  props: {
    character: {
      type: Object,
      required: true
    },
    users: {
      type: Array,
      required: true
    }
  },
  emits: ['send', 'close'],
  setup() {
    return {
      messageTypesList: Object.values(messageTypes)
    }
  },
  data() {
    return {
      selectedType: 'text',
      isRight: false,  // false=左侧，true=右侧
      textContent: '',
      // 图片消息
      imageFile: null,
      imagePreview: '',
      // 红包消息
      redpacketAmount: 0,
      redpacketRemark: '恭喜发财，大吉大利',
      // 转账消息
      transferAmount: 0,
      transferRemark: ''
    }
  },
  computed: {
    canSend() {
      switch (this.selectedType) {
        case 'text':
          return this.textContent.trim().length > 0
        case 'image':
          return !!this.imageFile
        case 'redpacket':
          return this.redpacketAmount > 0
        case 'transfer':
          return this.transferAmount > 0
        default:
          return false
      }
    }
  },
  methods: {
    selectType(typeKey) {
      const type = messageTypes[typeKey]
      if (!type.enabled) return
      this.selectedType = typeKey
    },

    send() {
      if (!this.canSend) return

      // 查找或创建用户
      let user = this.users.find(u => u.name === this.character.nickname)
      if (!user) {
        const newUserId = this.users.length > 0
          ? Math.max(...this.users.map(u => u.id)) + 1
        : 1
        // 直接使用 avatarUrl 作为头像路径（完整路径，以 / 开头）
        // avatarUrl 格式：/avatars/xxx.jpg 或 /avatars/group/xxx.jpg
        user = {
          id: newUserId,
          name: this.character.nickname,
          avatar: this.character.avatarUrl
        }
      }

      // 根据消息类型创建不同的数据
      let messageData = {}
      switch (this.selectedType) {
        case 'text':
          messageData = { content: this.textContent.trim() }
          break
        case 'image':
          messageData = {
            file: this.imagePreview,
            fileName: this.imageFile.name
          }
          break
        case 'redpacket':
          messageData = {
            amount: this.redpacketAmount,
            remark: this.redpacketRemark || '恭喜发财，大吉大利'
          }
          break
        case 'transfer':
          messageData = {
            amount: this.transferAmount,
            remark: this.transferRemark || ''
          }
          break
      }

      // 创建消息，传入 isRight 参数
      const message = createMessage(this.selectedType, user.id, messageData, this.isRight)

      this.$emit('send', message, user)
      this.close()
    },

    // 图片选择
    selectImage() {
      this.$refs.imageInput.click()
    },

    handleImageSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.imageFile = file
        const reader = new FileReader()
        reader.onload = (e) => {
          this.imagePreview = e.target.result
        }
        reader.readAsDataURL(file)
      }
    },

    removeImage() {
      this.imageFile = null
      this.imagePreview = ''
      this.$refs.imageInput.value = ''
    },

    close() {
      this.resetData()
      this.$emit('close')
    },

    resetData() {
      this.selectedType = 'text'
      this.isRight = false
      this.textContent = ''
      this.imageFile = null
      this.imagePreview = ''
      this.redpacketAmount = 0
      this.redpacketRemark = '恭喜发财，大吉大利'
      this.transferAmount = 0
      this.transferRemark = ''
    }
  }
}
</script>

<style scoped>
.send-message-dialog {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
}

.dialog-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  width: 450px;
  max-width: 90vw;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.dialog-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
}

.message-types {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 0;
  border-top: 1px solid #eee;
  border-bottom: 1px solid #eee;
  margin-bottom: 16px;
}

.position-selector {
  display: flex;
  gap: 16px;
  padding: 8px 0;
  margin-bottom: 16px;
}

.position-option {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 14px;
  color: #333;
}

.position-option input[type="radio"] {
  cursor: pointer;
}

.position-option:hover {
  color: #07c160;
}

.type-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  background: #f5f5f5;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.type-tag:hover {
  background: #e8e8e8;
}

.type-tag.active {
  background: #e8f5e9;
  border-color: #07c160;
  color: #07c160;
}

.type-tag.disabled {
  opacity: 0.4;
  cursor: not-allowed;
  filter: grayscale(100%);
}

.type-tag.disabled:hover {
  background: #f5f5f5;
}

.editor-area {
  min-height: 150px;
}

.editor-area textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
  outline: none;
  transition: border-color 0.2s;
}

.editor-area textarea:focus {
  border-color: #07c160;
}

.placeholder-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 150px;
  color: #999;
  font-size: 14px;
  background: #f9f9f9;
  border-radius: 8px;
}

/* 图片上传 */
.image-upload-area {
  height: 150px;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  border: 2px dashed #ddd;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-placeholder:hover {
  border-color: #07c160;
  background: #f0fdf4;
}

.upload-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
}

.upload-hint {
  font-size: 12px;
  color: #999;
}

.image-preview {
  position: relative;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f5f5;
  border-radius: 8px;
}

.image-preview img {
  max-width: 100%;
  max-height: 140px;
  border-radius: 4px;
  object-fit: contain;
}

.remove-image {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: none;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
}

.remove-image:hover {
  background: rgba(0, 0, 0, 0.7);
}

/* 红包/转账编辑器 */
.redpacket-editor,
.transfer-editor {
  padding: 16px;
  background: #f9f9f9;
  border-radius: 8px;
}

.input-group {
  margin-bottom: 12px;
}

.input-group:last-child {
  margin-bottom: 0;
}

.input-group label {
  display: block;
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}

.input-group input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.input-group input:focus {
  border-color: #07c160;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}

.btn-cancel,
.btn-send {
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel {
  background: white;
  border: 1px solid #ddd;
  color: #333;
}

.btn-cancel:hover {
  background: #f5f5f5;
}

.btn-send {
  background: #07c160;
  border: none;
  color: white;
}

.btn-send:hover:not(:disabled) {
  background: #06ad56;
}

.btn-send:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
