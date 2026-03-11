import { defineStore } from 'pinia'

export const useChatStore = defineStore('chat', {
  state: () => ({
    // 聊天数据
    chatData: {
      title: '微信聊天',
      chatType: 'private',
      style: 'android',
      appearance: {
        signal: 4,
        networkType: 'WiFi',
        wifiSignal: 3,
        phoneTime: '14:25',
        charging: false,
        battery: 85,
        earpieceMode: false,
        unreadCount: 0,
        voiceMode: false,
        background: null
      },
      users: [],
      messages: []
    },
    // 资源列表
    avatars: [],
    emoticons: [],
    chatList: [],
    selectedChatFile: '',
    // 人物库
    characters: [],
    selectedCharIds: [],
    // UI 状态
    isRenderMode: false
  }),

  getters: {
    // 获取所有用户
    allUsers: (state) => state.chatData.users,

    // 获取选中的人物（用于发送者选择器）
    selectedCharacters: (state) => {
      return state.characters.filter(c => state.selectedCharIds.includes(c.id))
    }
  },

  actions: {
    // ============ 用户管理 ============
    setMeUser(userId) {
      this.chatData.users.forEach(u => {
        u.isMe = (u.id === userId)
      })
    },

    // 从人物库同步用户到 chatData.users
    syncUsersFromCharacters() {
      const newUsers = this.characters
        .filter(char => this.selectedCharIds.includes(char.id))
        .map((char, index) => ({
          id: index + 1,
          name: char.nickname,
          avatar: char.char_path,
          company: char.company
        }))

      this.chatData.users.splice(0, this.chatData.users.length, ...newUsers)
    },

    addUser() {
      const newId = this.chatData.users.length > 0
        ? Math.max(...this.chatData.users.map(u => u.id)) + 1
        : 1
      this.chatData.users.push({
        id: newId,
        name: '新用户',
        avatar: 'default_friend.png',
        company: null
      })
    },

    removeUser(index) {
      // Removing a user may cause IDs to become non-sequential.
      // This is a known design constraint when using explicit numeric IDs in the UI.
      // If you rely on sequential IDs elsewhere, consider re-indexing here or on-demand.
      this.chatData.users.splice(index, 1)
    },

    updateUser(index, userData) {
      this.chatData.users[index] = { ...this.chatData.users[index], ...userData }
    },

    // ============ 消息管理 ============
    // 生成唯一消息 ID
    _generateMessageId() {
      return `msg-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`
    },

    // 添加文字消息（指定发送者）
    addMessageText(content, userId) {
      this.chatData.messages.push({
        id: this._generateMessageId(),
        type: 'text',
        content: content,
        userId: userId,
        isMe: false
      })
    },

    // 添加文字消息（通过人物库，自动创建用户）
    addMessageByText(content, userName, userAvatar) {
      // 查找是否已有该用户
      let user = this.chatData.users.find(u => u.name === userName)
      if (!user) {
        // 创建新用户
        const newUserId = this.chatData.users.length > 0
          ? Math.max(...this.chatData.users.map(u => u.id)) + 1
          : 1
        user = {
          id: newUserId,
          name: userName,
          avatar: userAvatar
        }
        this.chatData.users.push(user)
      }
      // 添加消息（默认左侧，isMe: false）
      this.chatData.messages.push({
        id: this._generateMessageId(),
        type: 'text',
        content: content,
        userId: user.id,
        isMe: false
      })
    },

    // 在指定位置插入消息
    insertMessage(index, message) {
      // 如果消息没有 ID，为其生成一个
      if (!message.id) {
        message.id = this._generateMessageId()
      }
      this.chatData.messages.splice(index, 0, message)
    },

    removeMessage(index) {
      this.chatData.messages.splice(index, 1)
    },

    updateMessage(index, messageData) {
      this.chatData.messages[index] = { ...this.chatData.messages[index], ...messageData }
    },

    moveMessage(fromIndex, toIndex) {
      const [moved] = this.chatData.messages.splice(fromIndex, 1)
      this.chatData.messages.splice(toIndex, 0, moved)
    },

    // ============ 外观设置 ============
    updateAppearance(updates) {
      this.chatData.appearance = { ...this.chatData.appearance, ...updates }
    },

    // ============ 资源管理 ============
    async loadAvatars() {
      try {
        const res = await fetch('/api/avatars')
        const data = await res.json()
        this.avatars = data.avatars || []
      } catch (e) {
        console.error('加载头像失败:', e)
      }
    },

    async loadEmoticons() {
      try {
        const res = await fetch('/api/emoticons')
        const data = await res.json()
        this.emoticons = data.emoticons || []
      } catch (e) {
        console.error('加载表情包失败:', e)
      }
    },

    async uploadAvatar(file) {
      const formData = new FormData()
      formData.append('file', file)

      try {
        const res = await fetch('/api/avatars', {
          method: 'POST',
          body: formData
        })
        if (res.ok) {
          await this.loadAvatars()
          return true
        }
        return false
      } catch (e) {
        console.error('上传头像失败:', e)
        return false
      }
    },

    // ============ 聊天记录管理 ============
    async loadChatList() {
      try {
        const res = await fetch('/api/chats')
        const data = await res.json()
        this.chatList = data.chats || []
      } catch (e) {
        console.error('加载聊天列表失败:', e)
      }
    },

    async loadChat(filename) {
      try {
        const res = await fetch(`/api/chats/${filename}`)
        const data = await res.json()
        Object.assign(this.chatData, data)
        this.selectedChatFile = filename
        // 为没有 ID 的消息生成唯一 ID
        this.chatData.messages.forEach(msg => {
          if (!msg.id) {
            msg.id = this._generateMessageId()
          }
        })
      } catch (e) {
        console.error('加载聊天记录失败:', e)
        throw e
      }
    },

    async saveChat() {
      try {
        const res = await fetch('/api/chats', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(this.chatData)
        })
        if (res.ok) {
          await this.loadChatList()
          return true
        }
        return false
      } catch (e) {
        console.error('保存失败:', e)
        return false
      }
    },

    async deleteChat(filename) {
      try {
        const res = await fetch(`/api/chats/${filename}`, {
          method: 'DELETE'
        })
        if (res.ok) {
          await this.loadChatList()
          return true
        }
        return false
      } catch (e) {
        console.error('删除失败:', e)
        return false
      }
    },

    async renameChat(oldFilename, newFilename) {
      try {
        const res = await fetch(`/api/chats/${encodeURIComponent(oldFilename)}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ newFilename })
        })
        if (res.ok) {
          await this.loadChatList()
          return true
        }
        const error = await res.json()
        throw new Error(error.detail || '重命名失败')
      } catch (e) {
        console.error('重命名失败:', e)
        throw e
      }
    },

    // ============ 导出截图 ============
    async exportImage(imageData, filename) {
      try {
        const res = await fetch('/api/export', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ imageData, filename })
        })
        return await res.json()
      } catch (e) {
        console.error('导出失败:', e)
        throw e
      }
    },

    // ============ 重置数据 ============
    resetChatData() {
      this.chatData = {
        title: '微信聊天',
        chatType: 'private',
        style: 'android',
        appearance: {
          signal: 4,
          networkType: 'WiFi',
          wifiSignal: 3,
          phoneTime: '14:25',
          charging: false,
          battery: 85,
          earpieceMode: false,
          unreadCount: 0,
          voiceMode: false,
          background: null
        },
        users: [],
        messages: []
      }
    },

    // ============ 人物库管理 ============
    async loadCharacters() {
      try {
        const res = await fetch('/api/characters')
        const data = await res.json()
        this.characters = data.characters || []
      } catch (e) {
        console.error('加载人物库失败:', e)
      }
    },

    toggleSelectCharacter(charId) {
      const index = this.selectedCharIds.indexOf(charId)
      if (index === -1) {
        this.selectedCharIds.push(charId)
        // 选中人物后自动同步到 users
        this.syncUsersFromCharacters()
      } else {
        this.selectedCharIds.splice(index, 1)
        this.syncUsersFromCharacters()
      }
    },

    async addCharacter(file) {
      try {
        const formData = new FormData()
        formData.append('file', file)
        const res = await fetch('/api/characters', {
          method: 'POST',
          body: formData
        })
        if (res.ok) {
          await this.loadCharacters()
          return true
        }
        return false
      } catch (e) {
        console.error('添加人物失败:', e)
        return false
      }
    },

    async deleteCharacter(charId, charPath) {
      try {
        const res = await fetch(`/api/characters/${charId}?char_path=${encodeURIComponent(charPath)}`, {
          method: 'DELETE'
        })
        if (res.ok) {
          const index = this.selectedCharIds.indexOf(charId)
          if (index !== -1) {
            this.selectedCharIds.splice(index, 1)
          }
          await this.loadCharacters()
          return true
        }
        return false
      } catch (e) {
        console.error('删除人物失败:', e)
        return false
      }
    },

    async saveCharacterChange(change) {
      try {
        const res = await fetch(`/api/characters/${change.charId}?char_path=${encodeURIComponent(change.charPath)}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            field: change.field,
            value: change.newValue
          })
        })
        if (res.ok) {
          const data = await res.json()
          console.log('保存成功:', data)
          return true
        }
        const error = await res.json()
        console.error('保存失败:', error)
        return false
      } catch (e) {
        console.error('保存人物修改失败:', e)
        return false
      }
    },

    async loadCharactersToCache() {
      const charsToLoad = this.characters.filter(c =>
        this.selectedCharIds.includes(c.id)
      )
      const charPaths = charsToLoad.map(c => c.char_path)

      if (charPaths.length === 0) {
        console.warn('没有选中的人物可加载')
        return false
      }

      try {
        const res = await fetch('/api/characters/load-to-cache', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ charPaths: charPaths })
        })
        if (res.ok) {
          const data = await res.json()
          console.log(`成功加载 ${data.count} 个人物到缓存`)
          return true
        }
        const error = await res.json()
        console.error('加载人物到缓存失败:', error)
        return false
      } catch (e) {
        console.error('加载人物到缓存失败:', e)
        return false
      }
    }
  }
})
