"""
微信聊天对话生成软件 - FastAPI 后端
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Literal, Union
import os
import json
import aiofiles
import shutil
from datetime import datetime

app = FastAPI(title="微信聊天生成器 API", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AVATARS_DIR = os.path.join(BASE_DIR, "avatars")
EMOTICONS_DIR = os.path.join(BASE_DIR, "emoticons")
CHATS_DIR = os.path.join(BASE_DIR, "chats")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
FILES_DIR = os.path.join(BASE_DIR, "files")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")

# 确保目录存在
for dir_path in [AVATARS_DIR, EMOTICONS_DIR, CHATS_DIR, IMAGES_DIR, FILES_DIR, EXPORTS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

# ============ 数据模型 ============

class Appearance(BaseModel):
    signal: int = Field(4, ge=1, le=4, description="手机信号强度")
    networkType: Literal["WiFi", "3G", "4G", "5G"] = Field("WiFi", description="网络类型")
    wifiSignal: int = Field(3, ge=1, le=3, description="WiFi 信号强度")
    phoneTime: str = Field("14:25", description="手机时间")
    charging: bool = Field(False, description="充电状态")
    battery: int = Field(85, ge=0, le=100, description="电池电量")
    earpieceMode: bool = Field(False, description="听筒模式")
    unreadCount: int = Field(0, ge=0, description="未读消息数")
    voiceMode: bool = Field(False, description="语音模式")
    background: Optional[str] = Field(None, description="聊天背景图片路径")

class User(BaseModel):
    id: int
    name: str
    avatar: str
    isMe: bool = False
    company: Optional[str] = None

class TextMessage(BaseModel):
    type: Literal["text"] = "text"
    content: str
    userId: int

class ImageMessage(BaseModel):
    type: Literal["image"] = "image"
    file: str
    userId: int

class FileMessage(BaseModel):
    type: Literal["file"] = "file"
    fileName: str
    fileSize: str
    fileType: str
    userId: int

class VoiceMessage(BaseModel):
    type: Literal["voice"] = "voice"
    duration: int
    userId: int
    transcribed: Optional[str] = None

class RedPacketMessage(BaseModel):
    type: Literal["redpacket"] = "redpacket"
    amount: float
    userId: int
    remark: Optional[str] = None
    isGot: Optional[bool] = None

class TransferMessage(BaseModel):
    type: Literal["transfer"] = "transfer"
    amount: float
    userId: int
    remark: Optional[str] = None
    isGot: Optional[bool] = None

class EmotionMessage(BaseModel):
    type: Literal["emotion"] = "emotion"
    content: str
    userId: int
    file: Optional[str] = None

class NoticeMessage(BaseModel):
    type: Literal["notice"] = "notice"
    content: str
    isSystem: bool = True

Message = Union[TextMessage, ImageMessage, FileMessage, VoiceMessage,
                RedPacketMessage, TransferMessage, EmotionMessage, NoticeMessage]

class ChatData(BaseModel):
    title: str
    chatType: Literal["private", "group"]
    style: Literal["android", "windows"]
    appearance: Appearance
    users: List[User]
    messages: List[Message]

# ============ 聊天记录 API ============

@app.get("/api/chats")
async def get_chats():
    """获取聊天记录列表"""
    chats = []
    if os.path.exists(CHATS_DIR):
        for filename in os.listdir(CHATS_DIR):
            if filename.endswith(".json"):
                chats.append({
                    "filename": filename,
                    "modified": datetime.fromtimestamp(
                        os.path.getmtime(os.path.join(CHATS_DIR, filename))
                    ).isoformat()
                })
    return {"chats": chats}

@app.get("/api/chats/{filename}")
async def get_chat(filename: str):
    """获取单个聊天记录"""
    filepath = os.path.join(CHATS_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="聊天记录不存在")

    async with aiofiles.open(filepath, "r", encoding="utf-8") as f:
        content = await f.read()
        return json.loads(content)

@app.post("/api/chats")
async def create_chat(chat_data: ChatData):
    """创建聊天记录"""
    filename = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = os.path.join(CHATS_DIR, filename)

    async with aiofiles.open(filepath, "w", encoding="utf-8") as f:
        await f.write(json.dumps(chat_data.model_dump(), ensure_ascii=False, indent=2))

    return {"filename": filename, "message": "聊天记录创建成功"}

@app.put("/api/chats/{filename}")
async def update_chat(filename: str, chat_data: ChatData):
    """更新聊天记录"""
    filepath = os.path.join(CHATS_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="聊天记录不存在")

    async with aiofiles.open(filepath, "w", encoding="utf-8") as f:
        await f.write(json.dumps(chat_data.model_dump(), ensure_ascii=False, indent=2))

    return {"message": "聊天记录更新成功"}

@app.delete("/api/chats/{filename}")
async def delete_chat(filename: str):
    """删除聊天记录"""
    filepath = os.path.join(CHATS_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="聊天记录不存在")

    os.remove(filepath)
    return {"message": "聊天记录删除成功"}

# ============ 头像管理 API ============

@app.get("/api/avatars")
async def get_avatars():
    """获取头像列表"""
    avatars = []
    if os.path.exists(AVATARS_DIR):
        for filename in os.listdir(AVATARS_DIR):
            if filename.lower().endswith((".jpg", ".jpeg", ".png", ".gif")):
                avatar_path = os.path.join(AVATARS_DIR, filename)
                # 解析公司名
                company = None
                if "【" in filename and "】" in filename:
                    start = filename.index("【") + 1
                    end = filename.index("】")
                    company = filename[start:end]

                avatars.append({
                    "filename": filename,
                    "url": f"/avatars/{filename}",
                    "company": company
                })
    return {"avatars": avatars}

@app.post("/api/avatars")
async def upload_avatar(file: UploadFile = File(...)):
    """上传头像"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名为空")

    # 验证文件类型
    allowed_extensions = [".jpg", ".jpeg", ".png", ".gif"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型，仅支持：{', '.join(allowed_extensions)}")

    filepath = os.path.join(AVATARS_DIR, file.filename)

    async with aiofiles.open(filepath, "wb") as out_file:
        content = await file.read()
        await out_file.write(content)

    return {"filename": file.filename, "message": "头像上传成功"}

# ============ 表情包管理 API ============

@app.get("/api/emoticons")
async def get_emoticons():
    """获取表情包列表"""
    emoticons = []
    if os.path.exists(EMOTICONS_DIR):
        for filename in os.listdir(EMOTICONS_DIR):
            if filename.lower().endswith(".gif"):
                emoticons.append({
                    "filename": filename,
                    "url": f"/emoticons/{filename}",
                    "name": os.path.splitext(filename)[0]
                })
    return {"emoticons": emoticons}

@app.post("/api/emoticons")
async def upload_emoticon(file: UploadFile = File(...)):
    """上传表情包"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名为空")

    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext != ".gif":
        raise HTTPException(status_code=400, detail="表情包必须是 GIF 格式")

    filepath = os.path.join(EMOTICONS_DIR, file.filename)

    async with aiofiles.open(filepath, "wb") as out_file:
        content = await file.read()
        await out_file.write(content)

    return {"filename": file.filename, "message": "表情包上传成功"}

# ============ 渲染 API ============

@app.post("/api/render")
async def render_chat(chat_data: ChatData):
    """渲染聊天界面并返回截图"""
    # 这个 API 会调用前端渲染页面，然后截图
    # 实际截图功能由前端 html2canvas 实现
    return {
        "message": "请在前端页面进行渲染和截图",
        "chatData": chat_data.model_dump()
    }

# ============ 导出图片 API ============

@app.post("/api/export")
async def export_image(data: dict):
    """保存导出的图片"""
    if "filename" not in data or "imageData" not in data:
        raise HTTPException(status_code=400, detail="缺少 filename 或 imageData")

    filename = data["filename"]
    image_data = data["imageData"]

    # 移除 base64 前缀
    if "," in image_data:
        image_data = image_data.split(",")[1]

    import base64
    filepath = os.path.join(EXPORTS_DIR, filename)

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(base64.b64decode(image_data))

    return {"filename": filename, "url": f"/exports/{filename}"}

@app.get("/api/exports")
async def get_exports():
    """获取导出列表"""
    exports = []
    if os.path.exists(EXPORTS_DIR):
        for filename in os.listdir(EXPORTS_DIR):
            if filename.lower().endswith((".jpg", ".jpeg", ".png")):
                exports.append({
                    "filename": filename,
                    "url": f"/exports/{filename}",
                    "modified": datetime.fromtimestamp(
                        os.path.getmtime(os.path.join(EXPORTS_DIR, filename))
                    ).isoformat()
                })
    return {"exports": exports}

# ============ 静态文件挂载 ============

app.mount("/avatars", StaticFiles(directory=AVATARS_DIR), name="avatars")
app.mount("/emoticons", StaticFiles(directory=EMOTICONS_DIR), name="emoticons")
app.mount("/exports", StaticFiles(directory=EXPORTS_DIR), name="exports")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
