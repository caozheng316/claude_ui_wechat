"""
微信聊天对话生成软件 - FastAPI 后端
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Union
import os
import json
import aiofiles
import shutil
import base64
import hashlib
from datetime import datetime

app = FastAPI(title="微信聊天生成器 API", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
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
CACHE_DIR = os.path.join(BASE_DIR, ".cache")
CHARACTERS_DIR = os.path.join(BASE_DIR, "characters")

# 确保目录存在
for dir_path in [AVATARS_DIR, EMOTICONS_DIR, CHATS_DIR, IMAGES_DIR, FILES_DIR, EXPORTS_DIR, CACHE_DIR, CHARACTERS_DIR]:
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
async def create_chat(chat_data: ChatData, filename: Optional[str] = None):
    """创建聊天记录"""
    # 如果没有提供文件名，则自动生成
    if not filename:
        filename = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    elif not filename.endswith('.json'):
        filename = filename + '.json'

    filepath = os.path.join(CHATS_DIR, filename)

    async with aiofiles.open(filepath, "w", encoding="utf-8") as f:
        await f.write(json.dumps(chat_data.model_dump(), ensure_ascii=False, indent=2))

    return {"filename": filename, "message": "聊天记录创建成功"}

@app.put("/api/chats/{filename}")
async def update_chat(filename: str, chat_data: Optional[ChatData] = None, newFilename: Optional[str] = None):
    """更新聊天记录或重命名文件"""
    filepath = os.path.join(CHATS_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="聊天记录不存在")

    # 如果提供了 newFilename，则执行重命名操作
    if newFilename:
        if not newFilename.endswith('.json'):
            newFilename = newFilename + '.json'
        new_filepath = os.path.join(CHATS_DIR, newFilename)
        if os.path.exists(new_filepath):
            raise HTTPException(status_code=400, detail="目标文件名已存在")
        os.rename(filepath, new_filepath)
        return {"filename": newFilename, "message": "重命名成功"}

    # 否则更新聊天内容
    if chat_data is None:
        raise HTTPException(status_code=400, detail="需要提供聊天数据")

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

# ============ 人物库 API ============

class CharacterUpdate(BaseModel):
    field: str
    value: str
    company: Optional[str] = None

class CharacterLoadToCache(BaseModel):
    charPaths: List[str]

def generate_char_id(filepath: str) -> str:
    """基于文件路径生成稳定的 ID"""
    return 'char_' + hashlib.md5(filepath.encode()).hexdigest()[:10]

def get_file_extension(filename: str) -> str:
    """获取文件扩展名（包括 . 前缀，如果有的话；否则直接返回扩展名）"""
    # 先尝试标准的 .xxx 格式
    if '.' in filename:
        _, ext = os.path.splitext(filename)
        return ext.lower() if ext else ''
    # 处理 xxxjpg 格式（没有 .）
    lower = filename.lower()
    for ext in ['jpg', 'jpeg', 'png']:
        if lower.endswith(ext):
            return '.' + ext  # 标准化为 .ext 格式
    return ''

def is_image_file(filename: str) -> bool:
    """检查文件是否为图片（支持 .jpg 和 jpg 两种格式）"""
    lower = filename.lower()
    return (lower.endswith('.jpg') or lower.endswith('.jpeg') or
            lower.endswith('.png') or lower.endswith('jpg') or
            lower.endswith('jpeg') or lower.endswith('png'))

def get_name_without_ext(filename: str) -> str:
    """获取不含扩展名的文件名（支持 .jpg 和 jpg 两种格式）"""
    # 先尝试标准的 .xxx 格式
    if '.' in filename:
        return os.path.splitext(filename)[0]
    # 处理 xxxjpg 格式
    for ext in ['jpg', 'jpeg', 'png']:
        if filename.lower().endswith(ext):
            return filename[:-len(ext)]
    return filename

@app.get("/api/characters")
async def get_characters():
    """获取人物库列表（包括子文件夹）"""
    characters = []

    # 扫描 avatars 目录（包括子文件夹）
    for root, dirs, files in os.walk(AVATARS_DIR):
        # 跳过.cache 和隐藏文件夹
        if '.cache' in root or os.path.basename(root).startswith('.'):
            continue

        # 计算相对路径作为分组
        rel_path = os.path.relpath(root, AVATARS_DIR)
        group = None if rel_path == '.' else rel_path.replace(os.sep, '/')

        for filename in files:
            if is_image_file(filename):
                # 构建文件路径
                filepath = os.path.join(root, filename)
                rel_filepath = os.path.relpath(filepath, BASE_DIR)

                # 生成稳定的 ID
                char_id = generate_char_id(rel_filepath)

                # 解析文件名
                name_without_ext = get_name_without_ext(filename)

                # 解析公司名【】
                company = None
                nickname = name_without_ext
                if '【' in name_without_ext and '】' in name_without_ext:
                    start = name_without_ext.index('【') + 1
                    end = name_without_ext.index('】')
                    company = name_without_ext[start:end]
                    nickname = name_without_ext.replace(f'【{company}】', '')

                characters.append({
                    'id': char_id,
                    'filename': filename,
                    'nickname': nickname,
                    'company': company,
                    'group': group,  # 根目录为 None，不是 'root'
                    'char_path': rel_filepath,  # 相对于 BASE_DIR 的路径
                    'path': rel_filepath,
                    'avatarUrl': f'/{rel_filepath}',
                    'isMe': False
                })

    return {'characters': characters}

@app.post("/api/characters")
async def add_character(file: UploadFile = File(...)):
    """添加人物（上传头像）"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名为空")
    
    # 验证文件类型
    allowed_extensions = ['.jpg', '.jpeg', '.png']
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型，仅支持：{', '.join(allowed_extensions)}")
    
    # 保存到 avatars 目录
    filepath = os.path.join(AVATARS_DIR, file.filename)
    
    # 如果文件已存在，添加后缀
    base, ext = os.path.splitext(file.filename)
    counter = 1
    while os.path.exists(filepath):
        filepath = os.path.join(AVATARS_DIR, f"{base}_{counter}{ext}")
        counter += 1
    
    async with aiofiles.open(filepath, "wb") as out_file:
        content = await file.read()
        await out_file.write(content)
    
    return {'filename': os.path.basename(filepath), 'message': '人物添加成功'}

@app.put("/api/characters/{char_id}")
async def update_character(char_id: str, update: CharacterUpdate):
    """修改人物信息（昵称/公司名）- 实际重命名文件"""
    # 从请求体中获取 char_path（通过单独的字段传递，而不是从 field 获取）
    char_path = getattr(update, 'char_path', None)
    if not char_path:
        raise HTTPException(status_code=400, detail="需要提供 char_path 信息（通过 char_path 字段传递）")

    filepath = os.path.join(BASE_DIR, char_path)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"文件不存在：{filepath}")

    # 获取当前文件名信息
    directory = os.path.dirname(filepath)
    filename = os.path.basename(filepath)

    # 正确解析扩展名（处理 .jpg 和 jpg 两种格式）
    ext = get_file_extension(filename)
    name_without_ext = filename[:-len(ext)] if ext else filename

    # 解析当前的昵称和公司名
    current_company = None
    current_nickname = name_without_ext
    if '【' in name_without_ext and '】' in name_without_ext:
        start = name_without_ext.index('【') + 1
        end = name_without_ext.index('】')
        current_company = name_without_ext[start:end]
        current_nickname = name_without_ext.replace(f'【{current_company}】', '')

    # 从请求体中获取新值
    new_nickname = update.value if update.value else current_nickname
    new_company = update.company if hasattr(update, 'company') else current_company

    # 构建新文件名（始终使用标准的 .ext 格式）
    if new_company:
        new_filename = f"{new_nickname}【{new_company}】{ext}"
    else:
        new_filename = f"{new_nickname}{ext}"

    new_filepath = os.path.join(directory, new_filename)

    # 检查是否已存在
    if new_filepath != filepath and os.path.exists(new_filepath):
        raise HTTPException(status_code=400, detail=f"新文件名已存在：{new_filename}")

    # 重命名文件
    os.rename(filepath, new_filepath)

    return {'message': '文件重命名成功', 'new_path': os.path.relpath(new_filepath, BASE_DIR)}

@app.put("/api/characters/{char_id}/avatar")
async def replace_avatar(request: Request, char_id: str, file: UploadFile = File(...)):
    """替换头像 - 删除原文件，保存新文件（使用原文件名）"""
    # 从 query param 获取 char_path
    char_path = request.query_params.get('char_path')
    if not char_path:
        raise HTTPException(status_code=400, detail="需要提供 char_path 参数")

    filepath = os.path.join(BASE_DIR, char_path)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"文件不存在：{filepath}")

    # 验证文件类型
    allowed_extensions = ['.jpg', '.jpeg', '.png']
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型：{file_ext}")

    # 获取目录
    directory = os.path.dirname(filepath)

    # 使用原文件名（保持扩展名）
    original_filename = os.path.basename(filepath)
    new_filepath = os.path.join(directory, original_filename)

    # 删除原文件
    os.remove(filepath)

    # 保存新文件
    async with aiofiles.open(new_filepath, "wb") as out_file:
        content = await file.read()
        await out_file.write(content)

    return {'message': '头像替换成功', 'new_path': os.path.relpath(new_filepath, BASE_DIR)}

@app.delete("/api/characters/{char_id}")
async def delete_character(request: Request, char_id: str):
    """删除人物 - 实际删除文件"""
    # 从 query param 获取 char_path
    char_path = request.query_params.get("char_path")
    if not char_path:
        raise HTTPException(status_code=400, detail="需要提供 char_path 参数")

    filepath = os.path.join(BASE_DIR, char_path)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="文件不存在")

    # 删除文件
    os.remove(filepath)

    return {'message': '文件删除成功'}

@app.post("/api/characters/load-to-cache")
async def load_characters_to_cache(data: CharacterLoadToCache):
    """加载选中的人物到缓存文件夹"""
    # 清空缓存文件夹
    for filename in os.listdir(CACHE_DIR):
        filepath = os.path.join(CACHE_DIR, filename)
        if os.path.isfile(filepath):
            os.remove(filepath)
    
    # 复制选中的文件到缓存
    copied_count = 0
    for char_path in data.charPaths:  # 使用路径而不是 ID
        src_filepath = os.path.join(BASE_DIR, char_path)
        if os.path.exists(src_filepath):
            filename = os.path.basename(src_filepath)
            dst_filepath = os.path.join(CACHE_DIR, filename)
            
            # 如果文件名冲突，添加后缀
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dst_filepath):
                dst_filepath = os.path.join(CACHE_DIR, f"{base}_{counter}{ext}")
                counter += 1
            
            shutil.copy2(src_filepath, dst_filepath)
            copied_count += 1
    
    return {'message': f'已加载 {copied_count} 个人物到缓存', 'count': copied_count}

# ============ 静态文件挂载 ============

app.mount("/avatars", StaticFiles(directory=AVATARS_DIR), name="avatars")
app.mount("/emoticons", StaticFiles(directory=EMOTICONS_DIR), name="emoticons")
app.mount("/exports", StaticFiles(directory=EXPORTS_DIR), name="exports")
app.mount("/characters", StaticFiles(directory=CHARACTERS_DIR), name="characters")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
