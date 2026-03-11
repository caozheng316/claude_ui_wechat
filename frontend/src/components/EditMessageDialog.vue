<template>
  <div class="edit-message-dialog" @click.self="close">
    <div class="dialog-content">
      <h3 class="dialog-title">编辑消息</h3>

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

      <!-- 文字消息编辑区 -->
      <div class="editor-area">
        <textarea
          v-if="selectedType === 'text'"
          v-model="textContent"
          placeholder="请输入消息内容..."
          rows="6"
          autofocus
        ></textarea>

        <!-- 图片消息编辑 -->
        <div v-else-if="selectedType === 'image'" class="image-edit-area">
          <div v-if="!imageFile && !existingImage" class="upload-placeholder" @click="selectImage">
            <span class="upload-icon">📷</span>
            <span class="upload-text">点击更换图片</span>
          </div>
          <div v-else class="image-preview">
            <img :src="imagePreview || existingImage" alt="图片预览" />
            <div class="image-actions">
              <button @click="selectImage">更换</button>
              <button @click="removeImage">删除</button>
            </div>
          </div>
          <input
            ref="imageInput"
            type="file"
            accept="image/jpeg,image/png"
            style="display: none"
            @change="handleImageSelect"
          />
        </div>

        <!-- 红包/转账编辑区 -->
        <div v-else-if="selectedType === 'redpacket' || selectedType === 'transfer'" class="redpacket-editor">
          <div class="input-group">
            <label>金额：</label>
            <input type="number" v-model="tempAmount" placeholder="0.00" step="0.01" min="0" />
          </div>
          <div class="input-group">
            <label>备注：</label>
            <input type="text" v-model="tempRemark" placeholder="恭喜发财，大吉大利" />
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
        <button @click="save" class="btn-save" :disabled="!canSave">保存</button>
      </div>
    </div>
  </div>
</template>

<script>
import { messageTypes } from '../messageTypes'

export default {
  name: 'EditMessageDialog',
  props: {
    message: {
      type: Object,
      required: true
    }
  },
  emits: ['save', 'close'],
  setup() {
    return {
      messageTypesList: Object.values(messageTypes)
    }
  },
  data() {
    return {
      selectedType: this.message.type || 'text',
      textContent: this.message.type === 'text' ? (this.message.content || '') : '',
      // 图片编辑
      imageFile: null,
      imagePreview: '',
      existingImage: this.message.type === 'image' ? (this.message.data?.file || '') : '',
      // 红包/转账
      tempAmount: 0,
      tempRemark: ''
    }
  },
  computed: {
    canSave() {
      if (this.selectedType === 'text') {
        return this.textContent.trim().length > 0
      }
      return true  // 其他类型暂时允许保存
    }
  },
  methods: {
    selectType(typeKey) {
      const type = messageTypes[typeKey]
      if (!type.enabled) return
      this.selectedType = typeKey
      // 切换类型时尝试转换数据
      this.convertData(typeKey)
    },

    // 数据类型转换
    convertData(typeKey) {
      const originalContent = this.textContent
      if (typeKey === 'text') {
        // 其他类型转文字：使用现有文本或备注
        if (!this.textContent && this.message.data?.remark) {
          this.textContent = this.message.data.remark
        }
      } else if (typeKey === 'redpacket' || typeKey === 'transfer') {
        // 文字转红包/转账：尝试从文字中提取金额
        const match = originalContent.match(/[0-9]+(\.[0-9]{1,2})?/);
        if (match) {
          this.tempAmount = parseFloat(match[0])
          this.tempRemark = originalContent.replace(/[0-9]+(\.[0-9]{1,2})?/, '').trim()
        } else {
          this.tempAmount = this.message.data?.amount || 0
          this.tempRemark = this.message.data?.remark || ''
        }
      } else if (typeKey === 'image') {
        // 切换到图片类型，保留现有图片
        this.existingImage = this.message.data?.file || ''
      }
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
      this.existingImage = ''
      this.$refs.imageInput.value = ''
    },

    save() {
      if (!this.canSave) return

      const updates = {
        type: this.selectedType,
        data: {}
      }

      if (this.selectedType === 'text') {
        updates.content = this.textContent.trim()
      } else if (this.selectedType === 'image') {
        updates.data = {
          file: this.imagePreview || this.existingImage,
          fileName: this.imageFile?.name || this.message.data?.fileName || 'image.jpg'
        }
      } else if (this.selectedType === 'redpacket' || this.selectedType === 'transfer') {
        updates.data = {
          amount: this.tempAmount || 0,
          remark: this.tempRemark || ''
        }
      }

      this.$emit('save', updates)
      this.close()
    },

    close() {
      this.$emit('close')
    }
  }
}
</script>

<style scoped>
.edit-message-dialog {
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

/* 图片编辑区域 */
.image-edit-area {
  height: 150px;
}

.image-edit-area .upload-placeholder {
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

.image-edit-area .upload-placeholder:hover {
  border-color: #07c160;
  background: #f0fdf4;
}

.image-edit-area .upload-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.image-edit-area .upload-text {
  font-size: 14px;
  color: #333;
}

.image-edit-area .image-preview {
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f5f5f5;
  border-radius: 8px;
  padding: 8px;
}

.image-edit-area .image-preview img {
  max-width: 100%;
  max-height: 100px;
  border-radius: 4px;
  object-fit: contain;
}

.image-edit-area .image-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.image-edit-area .image-actions button {
  padding: 4px 12px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.image-edit-area .image-actions button:hover {
  background: #f5f5f5;
}

/* 红包/转账编辑器 */
.redpacket-editor {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-group label {
  font-size: 14px;
  color: #666;
}

.input-group input {
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.input-group input:focus {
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

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}

.btn-cancel,
.btn-save {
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

.btn-save {
  background: #07c160;
  border: none;
  color: white;
}

.btn-save:hover:not(:disabled) {
  background: #06ad56;
}

.btn-save:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
