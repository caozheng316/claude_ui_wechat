<template>
  <div class="ai-generator-panel">
    <div class="ai-intro">
      <p class="intro-text">通过 AI 快速生成或修改聊天记录</p>
      <p class="hint">💡 功能开发中，敬请期待...</p>
    </div>

    <div class="ai-input-section">
      <div class="form-group">
        <label>提示词模板</label>
        <select v-model="selectedTemplate" @change="applyTemplate" class="form-select">
          <option value="">选择模板...</option>
          <option value="greeting">开场问候</option>
          <option value="work">工作对话</option>
          <option value="casual">日常聊天</option>
          <option value="argument">争论场景</option>
          <option value="custom">自定义</option>
        </select>
      </div>

      <div class="form-group">
        <label>对话描述</label>
        <textarea 
          v-model="prompt" 
          placeholder="描述你想要的对话场景，例如：&#10;两个人讨论周末去哪里吃饭，最后决定去吃火锅"
          rows="6"
          class="form-textarea"
        ></textarea>
      </div>

      <div class="form-group">
        <label class="checkbox-label">
          <input type="checkbox" v-model="options.includeEmojis" />
          包含表情
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="options.includeImages" />
          包含图片
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="options.realisticTime" />
          真实时间间隔
        </label>
      </div>

      <button @click="generateChat" class="btn-generate" :disabled="isGenerating">
        {{ isGenerating ? '✨ 生成中...' : '✨ 生成对话' }}
      </button>
    </div>

    <!-- 生成结果预览 -->
    <div v-if="generatedResult" class="ai-result">
      <h4>生成结果</h4>
      <div class="result-preview">
        <pre>{{ generatedResult }}</pre>
      </div>
      <div class="result-actions">
        <button @click="applyResult" class="btn-apply">✓ 应用</button>
        <button @click="regenerate" class="btn-regenerate">🔄 重新生成</button>
      </div>
    </div>

    <!-- 使用指南 -->
    <div class="ai-guide">
      <h4>💡 使用指南</h4>
      <ul>
        <li>描述对话场景越详细，生成效果越好</li>
        <li>可以指定对话风格（正式/随意/幽默）</li>
        <li>支持指定参与人数和角色</li>
        <li>生成后可以手动调整</li>
      </ul>
    </div>
  </div>
</template>

<script>
import { useChatStore } from '../stores/chatStore'

export default {
  name: 'AIGeneratorPanel',
  setup() {
    const store = useChatStore()
    return {
      store
    }
  },
  data() {
    return {
      prompt: '',
      selectedTemplate: '',
      options: {
        includeEmojis: true,
        includeImages: false,
        realisticTime: true
      },
      isGenerating: false,
      generatedResult: null,
      templates: {
        greeting: '生成一个友好的开场问候对话，两个人互相打招呼并询问近况',
        work: '生成工作场景对话，讨论项目进度和任务分配',
        casual: '生成日常聊天对话，聊周末计划和兴趣爱好',
        argument: '生成争论场景对话，两个人对某个话题有不同看法'
      }
    }
  },
  methods: {
    applyTemplate() {
      if (this.selectedTemplate && this.templates[this.selectedTemplate]) {
        this.prompt = this.templates[this.selectedTemplate]
      }
    },
    async generateChat() {
      if (!this.prompt.trim()) {
        alert('请输入对话描述')
        return
      }

      this.isGenerating = true
      
      try {
        const result = await this.store.aiEdit({
          prompt: this.prompt,
          options: this.options
        })
        
        this.generatedResult = JSON.stringify(result, null, 2)
      } catch (e) {
        console.error('生成失败:', e)
        alert('生成失败：' + e.message)
      } finally {
        this.isGenerating = false
      }
    },
    applyResult() {
      alert('功能开发中...')
    },
    regenerate() {
      this.generatedResult = null
      this.generateChat()
    }
  }
}
</script>

<style scoped>
.ai-generator-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ai-intro {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 12px;
  border-radius: 6px;
}

.intro-text {
  font-size: 13px;
  color: #333;
  margin-bottom: 4px;
}

.hint {
  font-size: 12px;
  color: #666;
  font-style: italic;
}

.ai-input-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.form-group label {
  font-size: 12px;
  color: #666;
  font-weight: 500;
}

.form-select,
.form-textarea {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  font-family: inherit;
  width: 100%;
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 12px;
  color: #333;
  margin-bottom: 4px;
}

.btn-generate {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: bold;
  transition: transform 0.2s;
}

.btn-generate:hover {
  transform: translateY(-2px);
}

.btn-generate:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.ai-result {
  background: #f0fff4;
  border: 1px solid #c6f6d5;
  border-radius: 6px;
  padding: 12px;
}

.ai-result h4 {
  font-size: 13px;
  color: #2f855a;
  margin-bottom: 8px;
}

.result-preview {
  background: white;
  padding: 8px;
  border-radius: 4px;
  max-height: 150px;
  overflow-y: auto;
  margin-bottom: 8px;
}

.result-preview pre {
  font-size: 11px;
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.result-actions {
  display: flex;
  gap: 8px;
}

.btn-apply,
.btn-regenerate {
  flex: 1;
  padding: 6px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.btn-apply {
  background: #48bb78;
  color: white;
}

.btn-regenerate {
  background: #e2e8f0;
  color: #333;
}

.ai-guide {
  background: #fffbeb;
  border: 1px solid #fecd8f;
  border-radius: 6px;
  padding: 12px;
}

.ai-guide h4 {
  font-size: 13px;
  color: #975a16;
  margin-bottom: 8px;
}

.ai-guide ul {
  margin: 0;
  padding-left: 20px;
}

.ai-guide li {
  font-size: 12px;
  color: #744210;
  margin-bottom: 4px;
}
</style>
