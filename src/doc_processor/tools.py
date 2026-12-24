import json
import os
import re
import requests
import uuid
import logging
from src.common.config import g_config
from io import BytesIO
import base64
from PIL import Image


def rmSpace(txt):
    txt = re.sub(r"([^a-z0-9.,]) +([^ ])", r"\1\2", txt, flags=re.IGNORECASE)
    return re.sub(r"([^ ]) +([^a-z0-9.,])", r"\1\2", txt, flags=re.IGNORECASE)


def findMaxDt(fnm):
    m = "1970-01-01 00:00:00"
    try:
        with open(fnm, "r") as f:
            while True:
                l = f.readline()
                if not l:
                    break
                l = l.strip("\n")
                if l == 'nan':
                    continue
                if l > m:
                    m = l
    except Exception as e:
        pass
    return m

  
def findMaxTm(fnm):
    m = 0
    try:
        with open(fnm, "r") as f:
            while True:
                l = f.readline()
                if not l:
                    break
                l = l.strip("\n")
                if l == 'nan':
                    continue
                if int(l) > m:
                    m = int(l)
    except Exception as e:
        pass
    return m



#PIL image to base64 str - png
def pil_image_to_base64(img: Image.Image) -> str:

    img_format = img.format
    if img_format == None:
        img_format = 'JPEG'

    format_str = 'JPEG'
    if 'png' == img_format.lower():
        format_str = 'PNG'
    if 'gif' == img_format.lower():
        format_str = 'gif'

    if img.mode == "P":
        img = img.convert('RGB')
    if img.mode == "RGBA":
        format_str = 'PNG'
        img_format = 'PNG'

    output_buffer = BytesIO()
    img.save(output_buffer, format=img_format)
    byte_data = output_buffer.getvalue()
    base64_str = base64.b64encode(byte_data).decode('utf-8')

    return base64_str

def image_bytes_to_base64(img) -> str:
    base64_str = base64.b64encode(img).decode('utf-8')
    return base64_str

def clean_image_attributes(md_data):
    # 清除width和height属性
    return re.sub(r'\{width="[^"]*"\s*height="[^"]*"\}', '', md_data)

def resize_image(input_path, bucket, resize_filename):
    """
        图片压缩,
    Args:
        input_path:

    Returns:

    """
    logging.info(input_path)
    # 分离路径和文件名
    file_dir, file_name_with_ext = os.path.split(input_path)

    # 分离文件名和扩展名
    file_name, file_extension = os.path.splitext(file_name_with_ext)

    # 添加 "compress" 到文件名
    new_file_name = f"{file_name}_compress{file_extension}"

    # 组合新的完整路径
    new_file_path = os.path.join(file_dir, new_file_name)

    # 定义新的尺寸，像素，高度按比例缩放
    new_width = g_config["pic_width"]
    upload_url = g_config["upload_img_url"]
    # 打开图片文件
    # img = Image.open(input_path)


    # 缩放图片
    try:
        # 打开图片文件
        img = Image.open(input_path)

        # 检查图像模式并转换为 RGB（避免 RGBA 模式问题）
        if img.mode in ("RGBA", "P"):
            logging.info(f"图像模式 {img.mode} 转换为 RGB")
            img = img.convert("RGB")

        # 计算新的高度，保持图片的宽高比不变
        new_height = int((img.height * new_width) / img.width)
        # 使用高质量的重采样方法调整图像大小
        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)



        resized_img.save(new_file_path)
    except (ValueError, OSError) as e:
        # 捕获与图像处理相关的异常
        logging.error(f"图片压缩失败: {e}")
        return ""  # 返回空字符串表示压缩失败
    # 发送POST请求上传图片
    img_bytes = None
    with open(new_file_path, 'rb') as fin:
        img_bytes = fin.read()
    try:
        response = requests.post(
            upload_url,
            files={'file': img_bytes},
            data={'path': bucket, 'fileName': resize_filename}
        )
        response.raise_for_status()  # 检查请求是否成功
        result = response.json()
        # logging.info(f"图片上传返回: {result}")
        upload_img_path = result.get('data')
    except requests.exceptions.RequestException as e:
        logging.error(f"图片上传失败: {e}")
        return ""  # 上传失败时返回空字符串

    # 返回图片Markdown链接
    return upload_img_path

