<template>
  <section class="ai-editor-panel">
    <h3>🤖 AI 编辑 <span class="badge beta">BETA</span></h3>
    
    <div class="ai-intro">
      <p>通过 AI 快速生成或修改聊天记录</p>
      <p class="hint">💡 功能开发中，敬请期待...</p>
    </div>

    <div class="ai-input-section">
      <div class="form-group">
        <label>提示词模板</label>
        <select v-model="selectedTemplate" @change="applyTemplate">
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
          rows="5"
        ></textarea>
      </div>

      <div class="form-group">
        <label>高级选项</label>
        <div class="checkbox-group">
          <label>
            <input type="checkbox" v-model="options.includeEmojis" />
            包含表情
          </label>
          <label>
            <input type="checkbox" v-model="options.includeImages" />
            包含图片
          </label>
          <label>
            <input type="checkbox" v-model="options.realisticTime" />
            真实时间间隔
          </label>
        </div>
      </div>

      <button @click="generateChat" class="btn-primary" :disabled="isGenerating">
        {{ isGenerating ? '生成中...' : '✨ 生成对话' }}
      </button>
    </div>

    <!-- 生成结果预览 -->
    <div v-if="generatedResult" class="ai-result">
      <h4>生成结果</h4>
      <div class="result-preview">
        <pre>{{ generatedResult }}</pre>
      </div>
      <div class="result-actions">
        <button @click="applyResult" class="btn-success">✓ 应用到聊天</button>
        <button @click="regenerate" class="btn-secondary">🔄 重新生成</button>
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
  </section>
</template>

<script>
import { useChatStore } from '../stores/chatStore'

export default {
  name: 'AIEditorPanel',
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
        // TODO: 调用 AI API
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
      // TODO: 将生成的结果应用到聊天数据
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
.ai-editor-panel h3 {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.badge.beta {
  font-size: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: bold;
}

.ai-intro {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 16px;
}

.ai-intro p {
  margin: 4px 0;
  font-size: 13px;
  color: #333;
}

.hint {
  font-size: 12px;
  color: #666;
  font-style: italic;
}

.ai-input-section {
  margin-bottom: 16px;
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

.form-group select,
.form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  font-family: inherit;
}

.form-group textarea {
  resize: vertical;
}

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 13px;
  color: #333;
}

.btn-primary {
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

.btn-primary:hover {
  transform: translateY(-2px);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.ai-result {
  margin-top: 16px;
  padding: 12px;
  background: #f0fff4;
  border: 1px solid #c6f6d5;
  border-radius: 6px;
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
  max-height: 200px;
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

.btn-success {
  flex: 1;
  padding: 8px;
  background: #48bb78;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.btn-secondary {
  flex: 1;
  padding: 8px;
  background: #e2e8f0;
  color: #333;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.ai-guide {
  margin-top: 16px;
  padding: 12px;
  background: #fffbeb;
  border: 1px solid #fecd8f;
  border-radius: 6px;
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
