<template>
  <div class="add-time-notice-dialog" @click.self="close">
    <div class="dialog-content">
      <h3 class="dialog-title">🕐 添加时间提示</h3>

      <!-- 录入方式选择 -->
      <div class="input-mode-selector">
        <label class="mode-option">
          <input type="radio" v-model="inputMode" value="free" />
          <span>自由输入</span>
        </label>
        <label class="mode-option">
          <input type="radio" v-model="inputMode" value="standard" />
          <span>标准时间</span>
        </label>
      </div>

      <!-- 自由输入模式 -->
      <div v-if="inputMode === 'free'" class="free-input-section">
        <label class="input-label">直接输入想显示的内容：</label>
        <input
          type="text"
          v-model="freeInputContent"
          placeholder="例如下午茶时间、会议开始等"
          class="free-input"
          autofocus
        />
        <div class="format-examples">
          <div class="example-title">示例：</div>
          <div class="example-list">
            <span class="example-tag">14:25</span>
            <span class="example-tag">昨天</span>
            <span class="example-tag">星期一</span>
            <span class="example-tag">下午茶时间</span>
            <span class="example-tag">会议开始</span>
          </div>
        </div>
      </div>

      <!-- 标准时间模式 -->
      <div v-else class="standard-time-section">
        <label class="input-label">请输入日期和时间：</label>
        <input
          type="datetime-local"
          v-model="standardTimeValue"
          class="standard-time-input"
        />
        <div class="preview-section">
          <div class="preview-label">将显示为：</div>
          <div class="preview-content">{{ formattedPreview }}</div>
        </div>
        <div class="format-rules">
          <div class="rules-title">微信格式化规则：</div>
          <div class="rules-list">
            <div class="rule-item">
              <span class="rule-condition">今天</span>
              <span class="rule-format">14:25</span>
            </div>
            <div class="rule-item">
              <span class="rule-condition">昨天</span>
              <span class="rule-format">昨天 14:25</span>
            </div>
            <div class="rule-item">
              <span class="rule-condition">3 天内</span>
              <span class="rule-format">星期一 14:25</span>
            </div>
            <div class="rule-item">
              <span class="rule-condition">7 天内</span>
              <span class="rule-format">星期一</span>
            </div>
            <div class="rule-item">
              <span class="rule-condition">今年内</span>
              <span class="rule-format">3 月 11 日</span>
            </div>
            <div class="rule-item">
              <span class="rule-condition">更早</span>
              <span class="rule-format">2025 年 3 月 11 日</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="dialog-actions">
        <button @click="close" class="btn-cancel">取消</button>
        <button @click="confirm" class="btn-confirm" :disabled="!canConfirm">确定</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AddTimeNoticeDialog',
  emits: ['confirm', 'close'],
  data() {
    return {
      inputMode: 'free',  // 'free' 或 'standard'
      freeInputContent: '',
      standardTimeValue: ''
    }
  },
  mounted() {
    // 默认填充当前时间
    this.standardTimeValue = this.getCurrentDatetimeLocal()
  },
  computed: {
    canConfirm() {
      if (this.inputMode === 'free') {
        return this.freeInputContent.trim().length > 0
      } else {
        return !!this.standardTimeValue
      }
    },

    formattedPreview() {
      if (!this.standardTimeValue) return ''
      return this.formatWechatTime(new Date(this.standardTimeValue))
    }
  },
  methods: {
    // 获取 datetime-local 格式的当前时间
    getCurrentDatetimeLocal() {
      const now = new Date()
      const year = now.getFullYear()
      const month = String(now.getMonth() + 1).padStart(2, '0')
      const day = String(now.getDate()).padStart(2, '0')
      const hours = String(now.getHours()).padStart(2, '0')
      const minutes = String(now.getMinutes()).padStart(2, '0')
      return `${year}-${month}-${day}T${hours}:${minutes}`
    },

    // 微信时间格式化规则
    formatWechatTime(date) {
      const now = new Date()
      const diffMs = now - date
      const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
      const diffHours = Math.floor(diffMs / (1000 * 60 * 60))

      // 处理未来时间（视为今天）
      if (diffMs < 0) {
        return this.formatTime(date)
      }

      // 今天：显示 HH:MM
      if (this.isSameDay(date, now)) {
        return this.formatTime(date)
      }

      // 昨天：显示 昨天 HH:MM
      if (diffDays === 1) {
        return `昨天 ${this.formatTime(date)}`
      }

      // 3 天内：显示 星期 X HH:MM
      if (diffDays <= 3) {
        return `${this.getWeekday(date)} ${this.formatTime(date)}`
      }

      // 7 天内：显示 星期 X
      if (diffDays <= 7) {
        return this.getWeekday(date)
      }

      // 今年内：显示 M 月 D 日
      if (date.getFullYear() === now.getFullYear()) {
        return `${date.getMonth() + 1}月${date.getDate()}日`
      }

      // 更早：显示 YYYY 年 M 月 D 日
      return `${date.getFullYear()}年${date.getMonth() + 1}月${date.getDate()}日`
    },

    // 格式化时间 HH:MM
    formatTime(date) {
      const hours = String(date.getHours()).padStart(2, '0')
      const minutes = String(date.getMinutes()).padStart(2, '0')
      return `${hours}:${minutes}`
    },

    // 判断是否同一天
    isSameDay(date1, date2) {
      return date1.getFullYear() === date2.getFullYear() &&
             date1.getMonth() === date2.getMonth() &&
             date1.getDate() === date2.getDate()
    },

    // 获取星期几
    getWeekday(date) {
      const weekdays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
      return weekdays[date.getDay()]
    },

    confirm() {
      let content = ''
      if (this.inputMode === 'free') {
        content = this.freeInputContent.trim()
      } else {
        content = this.formattedPreview
      }

      if (content) {
        this.$emit('confirm', content)
        this.close()
      }
    },

    close() {
      this.$emit('close')
    }
  }
}
</script>

<style scoped>
.add-time-notice-dialog {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10001;
}

.dialog-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  width: 420px;
  max-width: 90vw;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.dialog-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin: 0 0 20px 0;
}

.input-mode-selector {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.mode-option {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #333;
}

.mode-option input[type="radio"] {
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.input-label {
  display: block;
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.free-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.free-input:focus {
  border-color: #07c160;
}

.format-examples {
  margin-top: 12px;
}

.example-title {
  font-size: 13px;
  color: #999;
  margin-bottom: 8px;
}

.example-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.example-tag {
  padding: 4px 10px;
  background: #f5f5f5;
  border-radius: 4px;
  font-size: 12px;
  color: #666;
}

.standard-time-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.standard-time-input:focus {
  border-color: #07c160;
}

.preview-section {
  margin-top: 16px;
  padding: 12px;
  background: #f0fdf4;
  border-radius: 6px;
  border: 1px solid #d0f0d0;
}

.preview-label {
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}

.preview-content {
  font-size: 16px;
  color: #07c160;
  font-weight: 500;
}

.format-rules {
  margin-top: 16px;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 6px;
}

.rules-title {
  font-size: 13px;
  color: #666;
  margin-bottom: 10px;
  font-weight: 500;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.rule-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 10px;
  background: white;
  border-radius: 4px;
  font-size: 13px;
}

.rule-condition {
  color: #666;
}

.rule-format {
  color: #07c160;
  font-weight: 500;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 20px;
}

.btn-cancel,
.btn-confirm {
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

.btn-confirm {
  background: #07c160;
  border: none;
  color: white;
}

.btn-confirm:hover:not(:disabled) {
  background: #06ad56;
}

.btn-confirm:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
