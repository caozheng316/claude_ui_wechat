/**
 * 消息类型注册表
 * 每个消息类型定义：
 * - key: 类型的唯一标识
 * - label: 显示名称
 * - icon: 图标 emoji
 * - enabled: 是否启用（灰度显示）
 * - defaultData: 默认数据结构
 */

export const messageTypes = {
  text: {
    key: 'text',
    label: '文字',
    icon: '💬',
    enabled: true,
    defaultData: { content: '' }
  },
  voice: {
    key: 'voice',
    label: '语音',
    icon: '🎤',
    enabled: false,
    defaultData: { duration: 0, transcribed: '' }
  },
  redpacket: {
    key: 'redpacket',
    label: '红包',
    icon: '🧧',
    enabled: true,
    defaultData: { amount: 0, remark: '' }
  },
  transfer: {
    key: 'transfer',
    label: '转账',
    icon: '💰',
    enabled: true,
    defaultData: { amount: 0, remark: '' }
  },
  emotion: {
    key: 'emotion',
    label: '表情',
    icon: '😀',
    enabled: false,
    defaultData: { file: '', name: '' }
  },
  image: {
    key: 'image',
    label: '图片',
    icon: '🖼️',
    enabled: true,
    defaultData: { file: '', fileName: '' }
  },
  file: {
    key: 'file',
    label: '文件',
    icon: '📁',
    enabled: false,
    defaultData: { fileName: '', fileSize: '', fileType: '' }
  },
  time: {
    key: 'time',
    label: '时间',
    icon: '⏰',
    enabled: false,
    defaultData: { timestamp: '' }
  },
  notice: {
    key: 'notice',
    label: '通知',
    icon: '📢',
    enabled: false,
    defaultData: { content: '', isSystem: true }
  }
}

/**
 * 获取所有启用的消息类型
 */
export function getEnabledMessageTypes() {
  return Object.values(messageTypes).filter(type => type.enabled)
}

/**
 * 获取消息类型配置
 */
export function getMessageTypeConfig(key) {
  return messageTypes[key] || messageTypes.text
}

/**
 * 创建消息对象
 * 对于 text 和 notice 类型，content 放在消息根层级
 * 对于其他类型，特定字段放在 data 对象中
 */
export function createMessage(typeKey, userId, data = {}, isRight = false) {
  const config = getMessageTypeConfig(typeKey)
  const message = {
    type: typeKey,
    userId: userId,
    isMe: isRight  // isRight 直接赋值给 isMe
  }

  // text 和 notice 类型：content 放在根层级
  if (typeKey === 'text' || typeKey === 'notice') {
    message.content = data.content || ''
    // 其他额外数据放在 data 中
    const { content, ...restData } = data
    if (Object.keys(restData).length > 0) {
      message.data = { ...config.defaultData, ...restData }
    }
  } else {
    // 其他类型：所有数据放在 data 中
    message.data = { ...config.defaultData, ...data }
  }

  return message
}
