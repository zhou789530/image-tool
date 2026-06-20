import os
import uuid
import zipfile
import io
from flask import Flask, render_template, request, send_file
from PIL import Image

app = Flask(__name__)

# 允许上传的图片格式
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_and_crop(img, target_height, target_width):
    """
    核心裁切逻辑（基于你的代码增强版）
    1. 缩放高度到 target_height
    2. 宽度居中裁剪或补白到 target_width
    """
    original_width, original_height = img.size
    
    # 步骤1：按高度缩放
    scale = target_height / original_height
    new_width = int(original_width * scale)
    resized = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
    
    # 步骤2：处理宽度（你的逻辑是裁切，但为了防止宽度不足报错，这里增加“补白”）
    if new_width >= target_width:
        # 宽度足够：居中裁切（原汁原味的你的逻辑）
        left = (new_width - target_width) // 2
        cropped = resized.crop((left, 0, left + target_width, target_height))
        return cropped
    else:
        # 宽度不足：创建白色画布，把图片居中贴上去（新增安全机制）
        new_img = Image.new('RGB', (target_width, target_height), (255, 255, 255))
        left_padding = (target_width - new_width) // 2
        new_img.paste(resized, (left_padding, 0))
        return new_img

@app.route('/')
def index():
    # 这就是网站页面的入口
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_image():
    # 1. 检查是否有文件上传
    if 'image' not in request.files:
        return "请选择图片", 400
    file = request.files['image']
    if file.filename == '':
        return "未选择任何文件", 400
    if not allowed_file(file.filename):
        return "不支持的图片格式，请上传 JPG/PNG 等常见格式", 400

    try:
        # 2. 打开图片
        img = Image.open(file.stream)
        
        # 3. 调用你的核心逻辑，生成两张图（尺寸完全符合你原始代码的要求）
        img_1200 = process_and_crop(img, target_height=1200, target_width=800)  # 对应你的1200文件夹
        img_800 = process_and_crop(img, target_height=800, target_width=800)    # 对应你的800文件夹

        # 4. 将两张图片保存到内存中（不存硬盘，处理完直接发送）
        img_bytes_1200 = io.BytesIO()
        img_1200.save(img_bytes_1200, format='JPEG', quality=95)
        img_bytes_1200.seek(0)

        img_bytes_800 = io.BytesIO()
        img_800.save(img_bytes_800, format='JPEG', quality=95)
        img_bytes_800.seek(0)

        # 5. 打包成 ZIP 压缩包供用户下载（体验更好）
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            # 去除原扩展名，统一加 .jpg
            base_name = os.path.splitext(file.filename)[0]
            zf.writestr(f"{base_name}_800x1200.jpg", img_bytes_1200.read())
            zf.writestr(f"{base_name}_800x800.jpg", img_bytes_800.read())
        
        zip_buffer.seek(0)
        
        # 6. 返回压缩包给浏览器下载
        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"{base_name}_处理结果.zip"
        )

    except Exception as e:
        return f"图片处理出错，请检查文件是否损坏。错误信息：{str(e)}", 500

if __name__ == '__main__':
    # 启动网站，debug=True 方便你调试
    app.run(debug=True, host='0.0.0.0', port=5000)