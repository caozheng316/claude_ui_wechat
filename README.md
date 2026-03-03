# 微信聊天对话生成软件

## 项目结构

```
claude_ui_wechat/
├── backend/              # FastAPI 后端
│   ├── main.py          # 后端主程序
│   └── requirements.txt # Python 依赖
├── frontend/            # Vue.js 前端
│   ├── src/
│   │   ├── App.vue                    # 主应用组件
│   │   ├── main.js                    # 入口文件
│   │   └── components/
│   │       └── WechatChatRenderer.vue # 聊天渲染器组件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── avatars/             # 头像库
├── emoticons/           # 表情包库
├── chats/               # 聊天记录 JSON 文件
├── images/              # 图片消息库
├── files/               # 文件消息库
├── exports/             # 导出目录
└── start.bat            # Windows 启动脚本
```

## 快速开始

### Windows

双击运行 `start.bat` 即可自动启动前后端服务。

### 手动启动

1. 启动后端：
```bash
cd backend
pip install -r requirements.txt
python main.py
```

2. 启动前端：
```bash
cd frontend
npm install
npm run dev
```

## API 接口

- `GET /api/chats` - 获取聊天记录列表
- `GET /api/chats/{filename}` - 获取单个聊天记录
- `POST /api/chats` - 创建聊天记录
- `PUT /api/chats/{filename}` - 更新聊天记录
- `DELETE /api/chats/{filename}` - 删除聊天记录
- `GET /api/avatars` - 获取头像列表
- `POST /api/avatars` - 上传头像
- `GET /api/emoticons` - 获取表情包列表
- `POST /api/emoticons` - 上传表情包
- `POST /api/export` - 导出截图

## JSON 数据格式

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
    "battery": 85
  },
  "users": [
    {
      "id": 1,
      "name": "昵称",
      "avatar": "张三.jpg",
      "isMe": false,
      "company": "公司名"
    }
  ],
  "messages": [
    {
      "type": "text",
      "content": "你好",
      "userId": 1
    }
  ]
}
```

## 消息类型

- `text` - 文字消息
- `image` - 图片消息
- `file` - 文件消息
- `voice` - 语音消息
- `redpacket` - 红包消息
- `transfer` - 转账消息
- `emotion` - 表情包消息
- `notice` - 时间通知
