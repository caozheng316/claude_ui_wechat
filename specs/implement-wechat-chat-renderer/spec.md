# 微信聊天对话生成软件 Spec

## Why
开发一个微信聊天对话生成软件，用于学习研究。通过 Web 应用界面收集聊天数据，生成 JSON 格式的聊天记录，最终渲染为逼真的微信聊天界面截图。

## What Changes
- 创建 Python FastAPI 后端服务，提供 RESTful API
- 创建 Vue.js 前端应用，提供聊天记录编辑界面
- 实现微信聊天界面渲染器（支持 Android/Windows 风格）
- 实现聊天截图导出功能（JPG 格式）
- 预留 AI 生成 JSON 的接口

## Impact
- 新增完整的前后端分离 Web 应用
- 定义标准 JSON 数据格式，支持多种消息类型
- 支持外部工具（如 AI）直接生成 JSON 文件

---

## ADDED Requirements

### Requirement: 项目基础架构
系统 SHALL 提供 Python FastAPI 后端 + Vue.js 前端的基础架构。

#### Scenario: 项目结构初始化
- **WHEN** 开发者部署项目
- **THEN** 系统应包含以下目录结构：
  - `backend/` - Python FastAPI 后端
  - `frontend/` - Vue.js 前端
  - `avatars/` - 头像库
  - `emoticons/` - 表情包库
  - `chats/` - 聊天记录 JSON 文件
  - `images/` - 图片消息库
  - `files/` - 文件消息库
  - `exports/` - 导出目录

### Requirement: JSON 数据格式规范
系统 SHALL 定义标准的 JSON 聊天记录格式，支持多种消息类型。

#### Scenario: 聊天记录 JSON 结构
- **WHEN** 生成或读取聊天记录
- **THEN** JSON 文件应包含以下结构：
```json
{
  "title": "聊天标题",
  "chatType": "private|group",
  "style": "android|windows",
  "appearance": {
    "signal": 4,
    "networkType": "WiFi",
    "wifiSignal": 3,
    "phoneTime": "14:25",
    "charging": false,
    "battery": 85,
    "earpieceMode": false,
    "unreadCount": 0,
    "voiceMode": false,
    "background": null
  },
  "users": [
    {
      "id": 1,
      "name": "昵称",
      "avatar": "张三.jpg",
      "isMe": false,
      "company": "公司名（可选，企业微信）"
    }
  ],
  "messages": []
}
```

#### Scenario: 消息类型定义
- **WHEN** 创建消息
- **THEN** 系统应支持以下消息类型：
  - `text` - 文字消息（content, userId）
  - `image` - 图片消息（file, userId）
  - `file` - 文件消息（fileName, fileSize, fileType, userId）
  - `voice` - 语音消息（duration, userId, transcribed 可选）
  - `redpacket` - 红包消息（amount, userId, remark 可选, isGot 可选）
  - `transfer` - 转账消息（amount, userId, remark 可选, isGot 可选）
  - `emotion` - 表情包消息（content, userId, file 可选）
  - `notice` - 时间通知（content, isSystem）

### Requirement: 聊天界面渲染器
系统 SHALL 提供微信聊天界面渲染功能，支持 Android 和 Windows 两种风格。

#### Scenario: Android 风格渲染
- **WHEN** 用户选择 Android 风格
- **THEN** 渲染器应显示：
  - 顶部状态栏（时间、信号、网络、电量）
  - 导航栏（返回、标题、更多按钮）
  - 聊天区域（消息气泡、背景图）
  - 底部输入区（语音、输入框、表情、更多按钮）

#### Scenario: Windows 风格渲染
- **WHEN** 用户选择 Windows 风格
- **THEN** 渲染器应显示：
  - 标题栏（返回、标题、窗口控制按钮）
  - 聊天区域
  - 底部工具栏（表情、截图、文件、聊天、输入框、发送按钮）

#### Scenario: 消息气泡渲染
- **WHEN** 渲染消息
- **THEN** 系统应根据发送者显示：
  - "我"发送的消息：右侧绿色气泡
  - 他人发送的消息：左侧白色气泡
  - 群聊中显示发送者头像和昵称

### Requirement: 企业微信支持
系统 SHALL 支持企业微信用户显示。

#### Scenario: 企业微信用户识别
- **WHEN** 头像文件名包含【公司名】格式
- **THEN** 系统应：
  - 提取公司名并显示为橙色标签
  - 头像右下角显示橙色企业标识

### Requirement: 图片导出功能
系统 SHALL 支持将渲染的聊天界面导出为 JPG 图片。

#### Scenario: 导出聊天截图
- **WHEN** 用户点击导出按钮
- **THEN** 系统应：
  - 截取当前渲染的聊天界面
  - 生成 JPG 格式图片
  - 保存到 exports/ 目录
  - 提供下载链接

### Requirement: API 接口设计
系统 SHALL 提供 RESTful API 接口，支持前端和外部工具调用。

#### Scenario: 聊天记录 API
- **WHEN** 调用 API
- **THEN** 系统应提供以下接口：
  - `GET /api/chats` - 获取聊天记录列表
  - `GET /api/chats/{filename}` - 获取单个聊天记录
  - `POST /api/chats` - 创建聊天记录
  - `PUT /api/chats/{filename}` - 更新聊天记录
  - `DELETE /api/chats/{filename}` - 删除聊天记录
  - `POST /api/render` - 渲染聊天界面并返回截图
  - `GET /api/avatars` - 获取头像列表
  - `POST /api/avatars` - 上传头像
  - `GET /api/emoticons` - 获取表情包列表

#### Scenario: AI 生成 JSON 接口
- **WHEN** AI 工具调用 API
- **THEN** 系统应支持：
  - 直接 POST JSON 数据到 `/api/chats` 创建聊天记录
  - JSON 格式验证和错误提示
  - 自动关联头像、表情包资源

### Requirement: 前端编辑界面
系统 SHALL 提供直观的前端编辑界面。

#### Scenario: 外观设置
- **WHEN** 用户设置外观
- **THEN** 界面应提供：
  - 界面风格选择（Android/Windows）
  - 手机信号强度（1-4格）
  - 网络类型选择（WiFi/3G/4G/5G）
  - 手机时间设置
  - 充电状态开关
  - 电池电量滑块
  - 听筒模式开关
  - 未读消息数输入
  - 聊天标题输入
  - 语音模式开关
  - 聊天背景上传

#### Scenario: 消息编辑
- **WHEN** 用户添加消息
- **THEN** 界面应提供：
  - 消息类型选择
  - 发送者选择
  - 消息内容编辑
  - 消息预览
  - 消息排序和删除

#### Scenario: 用户管理
- **WHEN** 用户管理聊天参与者
- **THEN** 界面应提供：
  - 从头像库选择用户
  - 手动上传头像创建用户
  - 设置"我"的身份
  - 设置企业微信用户（添加公司名）

### Requirement: 资源管理
系统 SHALL 管理头像、表情包、图片等资源文件。

#### Scenario: 头像管理
- **WHEN** 管理头像资源
- **THEN** 系统应：
  - 支持上传 JPG/PNG/GIF 格式
  - 按命名规则解析昵称和公司名
  - 提供头像预览

#### Scenario: 表情包管理
- **WHEN** 管理表情包资源
- **THEN** 系统应：
  - 支持上传 GIF 格式
  - 文件名作为调用名
  - 提供表情包预览
