<template>
  <div class="character-library">
    <!-- 人物列表（树形结构） -->
    <div class="character-list">
      <!-- 根目录分组 -->
      <div class="group-section">
        <div class="group-header" @click="toggleGroup('root')">
          <span class="group-arrow">{{ expandedGroups['root'] ? '▼' : '▶' }}</span>
          <span class="group-name">📁 无分组 ({{ rootCharacters.length }}人)</span>
        </div>
        <div v-if="expandedGroups['root']" class="group-content">
          <div
            v-for="char in rootCharacters"
            :key="char.path + char.nickname"
            class="character-item"
          >
            <!-- 头像 -->
            <div class="char-avatar" @click.stop="sendMessageByCharacter(char)">
              <img :src="char.avatarUrl" :alt="char.nickname" />
              <div class="avatar-send-hint">💬</div>
            </div>

            <!-- 信息（昵称 + 公司名） -->
            <div class="char-info" @click.stop="editCharacterField(char.id)">
              <div class="char-nickname">
                {{ char.nickname }}
              </div>
              <div class="char-company">
                {{ char.company ? '【' + char.company + '】' : '' }}
              </div>
            </div>

            <!-- 删除按钮 -->
            <div class="char-actions">
              <button @click.stop="deleteCharacter(char.id, char.char_path)" class="btn-delete-icon" title="删除">
                🗑️
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 子文件夹分组 -->
      <div
        v-for="group in subGroups"
        :key="group"
        class="group-section"
      >
        <div class="group-header" @click="toggleGroup(group)">
          <span class="group-arrow">{{ expandedGroups[group] ? '▼' : '▶' }}</span>
          <span class="group-name">📁 {{ group }} ({{ getGroupCharacters(group).length }}人)</span>
        </div>
        <div v-if="expandedGroups[group]" class="group-content">
          <div
            v-for="char in getGroupCharacters(group)"
            :key="char.path + char.nickname"
            class="character-item"
          >
            <!-- 头像 -->
            <div class="char-avatar" @click.stop="sendMessageByCharacter(char)">
              <img :src="char.avatarUrl" :alt="char.nickname" />
              <div class="avatar-send-hint">💬</div>
            </div>

            <!-- 信息（昵称 + 公司名） -->
            <div class="char-info" @click.stop="editCharacterField(char.id)">
              <div class="char-nickname">
                {{ char.nickname }}
              </div>
              <div class="char-company">
                {{ char.company ? '【' + char.company + '】' : '' }}
              </div>
            </div>

            <!-- 删除按钮 -->
            <div class="char-actions">
              <button @click.stop="deleteCharacter(char.id, char.char_path)" class="btn-delete-icon" title="删除">
                🗑️
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="allCharacters.length === 0" class="empty-state">
        <p>暂无人物</p>
        <p class="hint">点击"添加人物"或拖拽图片到此处</p>
      </div>
    </div>

    <!-- 拖拽上传覆盖层 -->
    <div v-if="isDragging" class="drag-overlay">
      <div class="drag-content">
        <p>📁 释放以上传人物头像</p>
        <p class="hint">支持 JPG、PNG 格式</p>
      </div>
    </div>

    <!-- 发送消息弹窗 -->
    <SendMessageDialog
      v-if="sendingChar"
      :character="sendingChar"
      :users="chatData.users"
      @send="handleSendMessage"
      @close="sendingChar = null"
    />

    <!-- 添加时间提示弹窗 -->
    <AddTimeNoticeDialog
      v-if="showTimeDialog"
      @confirm="handleAddTimeNotice"
      @close="showTimeDialog = false"
    />
  </div>
</template>

<script>
import { useChatStore } from '../stores/chatStore'
import { storeToRefs } from 'pinia'
import SendMessageDialog from './SendMessageDialog.vue'
import AddTimeNoticeDialog from './AddTimeNoticeDialog.vue'

export default {
  name: 'CharacterLibrary',
  components: {
    SendMessageDialog,
    AddTimeNoticeDialog
  },
  setup() {
    const store = useChatStore()
    const { characters, selectedCharIds, chatData } = storeToRefs(store)
    return {
      characters,
      selectedCharIds,
      chatData,
      store
    }
  },
  data() {
    return {
      expandedGroups: {
        'root': true
      },
      isDragging: false,
      sendingChar: null,  // 正在发送消息的人物
      showTimeDialog: false  // 显示时间提示弹窗
    }
  },
  computed: {
    allCharacters() {
      return this.characters || []
    },
    rootCharacters() {
      return this.allCharacters.filter(c => !c.group)
    },
    subGroups() {
      const groups = new Set(this.allCharacters.map(c => c.group).filter(g => g && g !== 'root'))
      const sortedGroups = Array.from(groups).sort()
      sortedGroups.forEach(group => {
        if (this.expandedGroups[group] === undefined) {
          this.expandedGroups[group] = true
        }
      })
      return sortedGroups
    }
  },
  mounted() {
    this.setupDragAndDrop()
    this.refreshLibrary()
  },
  methods: {
    getGroupCharacters(group) {
      return this.allCharacters.filter(c => c.group === group)
    },
    toggleGroup(group) {
      this.expandedGroups[group] = !this.expandedGroups[group]
    },
    refreshLibrary() {
      this.store.loadCharacters()
    },
    // 点击人物发送消息
    sendMessageByCharacter(char) {
      this.sendingChar = char
    },

    // 发送消息
    handleSendMessage(message, user) {
      // 添加用户（如果不存在）
      const existingUser = this.chatData.users.find(u => u.id === message.userId)
      if (!existingUser) {
        this.chatData.users.push(user)
      }

      // 添加消息
      this.chatData.messages.push(message)
    },
    editCharacterField(charId, field) {
      const char = this.allCharacters.find(c => c.id === charId)
      if (!char) return

      this.showEditDialog(char)
    },

    showEditDialog(char) {
      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 9999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 400px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">修改人物信息</h3>
            <div style="margin-bottom: 16px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">昵称：</label>
              <input id="edit-nickname" type="text" value="${char.nickname}" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
            </div>
            <div style="margin-bottom: 16px;">
              <label style="display: block; margin-bottom: 4px; font-size: 14px; color: #666;">公司名（可选）：</label>
              <input id="edit-company" type="text" value="${char.company || ''}" placeholder="留空表示无公司名" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px;" />
            </div>
            <div style="margin-bottom: 20px;">
              <button id="edit-avatar" style="width: 100%; padding: 10px; border: 1px dashed #07c160; background: #f0fdf4; border-radius: 4px; cursor: pointer; color: #07c160; font-size: 14px;">📷 替换头像</button>
            </div>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="edit-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
              <button id="edit-save" style="padding: 8px 16px; border: none; background: #07c160; color: white; border-radius: 4px; cursor: pointer;">确定</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#edit-cancel')
      const saveBtn = dialog.querySelector('#edit-save')
      const avatarBtn = dialog.querySelector('#edit-avatar')
      const nicknameInput = dialog.querySelector('#edit-nickname')
      const companyInput = dialog.querySelector('#edit-company')

      cancelBtn.onclick = () => document.body.removeChild(dialog)

      // 替换头像按钮
      avatarBtn.onclick = () => {
        const input = document.createElement('input')
        input.type = 'file'
        input.accept = 'image/jpeg,image/png'
        input.onchange = async (e) => {
          const file = e.target.files[0]
          if (file) {
            const confirmed = confirm(`确定要替换"${char.nickname}"的头像吗？`)
            if (confirmed) {
              await this.replaceAvatar(char, file)
              document.body.removeChild(dialog)
            }
          }
        }
        input.click()
      }

      saveBtn.onclick = async () => {
        const newNickname = nicknameInput.value.trim()
        const newCompany = companyInput.value.trim()

        if (!newNickname) {
          alert('暱称不能为空')
          return
        }

        const success = await this.saveCharacterInfo(char, newNickname, newCompany)
        if (success) {
          document.body.removeChild(dialog)
        }
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') document.body.removeChild(dialog)
      }
    },

    async saveCharacterInfo(char, newNickname, newCompany) {
      try {
        const res = await fetch(`/api/characters/${char.id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            field: 'char_path',
            value: char.char_path,
            company: newCompany,
            nickname: newNickname
          })
        })

        if (res.ok) {
          alert('修改成功！')
          this.refreshLibrary()
          return true
        } else {
          const error = await res.json()
          alert('修改失败：' + (error.detail || '未知错误'))
          return false
        }
      } catch (e) {
        alert('修改失败：' + e.message)
        return false
      }
    },

    async replaceAvatar(char, file) {
      try {
        const formData = new FormData()
        formData.append('file', file)

        const url = `/api/characters/${char.id}/avatar?char_path=${encodeURIComponent(char.char_path)}`
        const res = await fetch(url, {
          method: 'PUT',
          body: formData
        })

        if (res.ok) {
          alert('头像替换成功！')
          this.refreshLibrary()
        } else {
          const error = await res.json()
          alert('替换失败：' + (error.detail || '未知错误'))
        }
      } catch (e) {
        alert('替换失败：' + e.message)
      }
    },
    addCharacter() {
      const input = document.createElement('input')
      input.type = 'file'
      input.accept = 'image/jpeg,image/png'
      input.multiple = true
      input.onchange = async (e) => {
        const files = Array.from(e.target.files)
        for (const file of files) {
          await this.store.addCharacter(file)
        }
        this.refreshLibrary()
      }
      input.click()
    },

    // 添加时间提示
    addTimeNotice() {
      this.showTimeDialog = true
    },

    // 处理添加时间提示
    handleAddTimeNotice(content) {
      // 插入 notice 类型的消息
      this.chatData.messages.push({
        type: 'notice',
        content: content
      })
    },
    async deleteCharacter(charId, charPath) {
      const char = this.allCharacters.find(c => c.id === charId)
      if (!char) return

      // 使用自定义确认对话框而不是原生 confirm()
      const dialog = document.createElement('div')
      dialog.innerHTML = `
        <div style="position: fixed; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 999999;">
          <div style="background: white; padding: 24px; border-radius: 12px; width: 320px; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
            <h3 style="margin: 0 0 16px 0; font-size: 18px;">确认删除</h3>
            <p style="margin: 0 0 20px 0; color: #666; font-size: 14px;">确定要删除"${char.nickname}"吗？此操作不可恢复。</p>
            <div style="display: flex; gap: 8px; justify-content: flex-end;">
              <button id="confirm-cancel" style="padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer; font-size: 14px;">取消</button>
              <button id="confirm-ok" style="padding: 8px 16px; border: none; background: #ef4444; color: white; border-radius: 4px; cursor: pointer; font-size: 14px;">删除</button>
            </div>
          </div>
        </div>
      `
      document.body.appendChild(dialog)

      const cancelBtn = dialog.querySelector('#confirm-cancel')
      const okBtn = dialog.querySelector('#confirm-ok')

      const cleanup = () => document.body.removeChild(dialog)

      cancelBtn.onclick = () => cleanup()

      okBtn.onclick = async () => {
        cleanup()
        const success = await this.store.deleteCharacter(charId, charPath)
        if (success) {
          this.refreshLibrary()
        } else {
          alert('删除失败')
        }
      }

      dialog.onkeydown = (e) => {
        if (e.key === 'Escape') {
          cleanup()
        }
      }
    },
    setupDragAndDrop() {
      const dropZone = this.$el

      dropZone.addEventListener('dragenter', (e) => {
        e.preventDefault()
        this.isDragging = true
      })

      dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault()
        if (e.relatedTarget === null || !dropZone.contains(e.relatedTarget)) {
          this.isDragging = false
        }
      })

      dropZone.addEventListener('dragover', (e) => {
        e.preventDefault()
      })

      dropZone.addEventListener('drop', async (e) => {
        e.preventDefault()
        this.isDragging = false

        const files = Array.from(e.dataTransfer.files).filter(f =>
          f.type === 'image/jpeg' || f.type === 'image/png'
        )

        for (const file of files) {
          await this.store.addCharacter(file)
        }
        this.refreshLibrary()
      })
    }
  }
}
</script>

<style scoped>
.character-library {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 300px;
}

.character-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
  min-height: 0;
}

.group-section {
  margin-bottom: 8px;
}

.group-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  background: #f5f5f5;
  border-radius: 4px;
  cursor: pointer;
  user-select: none;
}

.group-header:hover {
  background: #e8e8e8;
}

.group-arrow {
  font-size: 12px;
  color: #666;
}

.group-name {
  font-size: 13px;
  font-weight: bold;
  color: #333;
}

.group-content {
  padding-left: 8px;
}

.character-item {
  display: grid;
  grid-template-columns: 50px 1fr 40px;
  align-items: center;
  gap: 12px;
  padding: 10px;
  background: #f9f9f9;
  border-radius: 6px;
  margin-bottom: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.character-item:hover {
  background: #f0f0f0;
}

.char-avatar {
  position: relative;
  width: 50px;
  height: 50px;
  border-radius: 6px;
  overflow: hidden;
  cursor: pointer;
}

.char-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.char-avatar:hover .avatar-send-hint {
  opacity: 1;
}

.avatar-send-hint {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  opacity: 0;
  transition: opacity 0.2s;
}

.char-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 4px 6px;
  border-radius: 4px;
}

.char-info:hover {
  background: #e0e0e0;
}

.char-nickname {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.char-company {
  font-size: 12px;
  color: #666;
}

.char-actions {
  display: flex;
  justify-content: center;
  pointer-events: auto;
  z-index: 10000;
  position: relative;
}

.btn-delete-icon {
  background: none;
  border: none;
  font-size: 18px;
  cursor: pointer !important;
  opacity: 0.6;
  transition: all 0.2s;
  padding: 4px;
  border-radius: 4px;
  z-index: 10000;
  pointer-events: auto !important;
  position: relative;
}

.btn-delete-icon:hover {
  opacity: 1;
  background: #fee2e2;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #999;
}

.empty-state p {
  margin: 4px 0;
}

.empty-state .hint {
  font-size: 12px;
  color: #bbb;
}

.hint {
  font-size: 12px;
  color: #999;
  margin-left: 8px;
}

.drag-overlay {
  position: absolute;
  inset: 0;
  background: rgba(7, 193, 96, 0.1);
  border: 4px dashed #07c160;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  pointer-events: none;
}

.drag-content {
  background: white;
  padding: 40px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.drag-content p {
  font-size: 18px;
  color: #333;
  margin: 8px 0;
}

.drag-content .hint {
  font-size: 14px;
  color: #666;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.btn-primary {
  background: #07c160;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-secondary {
  background: #e0e0e0;
  color: #333;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
</style>
