"""
生成默认占位头像
"""
from PIL import Image, ImageDraw, ImageFont

def create_default_avatar(filename, bg_color, text, text_color=(255, 255, 255)):
    """创建一个占位头像"""
    size = (200, 200)

    # 创建图像
    img = Image.new('RGB', size, color=bg_color)
    draw = ImageDraw.Draw(img)

    # 绘制圆形背景
    draw.ellipse([0, 0, 200, 200], fill=bg_color)

    # 尝试使用系统字体
    try:
        font = ImageFont.truetype("simhei.ttf", 60)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except:
            font = ImageFont.load_default()

    # 获取文字位置
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (200 - text_width) // 2
    y = (200 - text_height) // 2

    # 绘制文字
    draw.text((x, y), text, fill=text_color, font=font)

    # 保存
    img.save(filename)
    print(f"已创建头像：{filename}")

if __name__ == "__main__":
    # 创建默认头像
    create_default_avatar("avatars/default_me.png", "#07c160", "我")
    create_default_avatar("avatars/default_friend.png", "#1890ff", "友")
    print("默认头像创建完成！")
