import os
import imghdr
from typing import Optional, BinaryIO
from filetype import guess  # 需要安装: pip install filetype


def is_valid_image(file: BinaryIO, allowed_extensions: list = None) -> bool:
    """
    验证文件是否为有效图片，同时检查后缀名和文件类型

    参数:
        file: 二进制文件对象
        allowed_extensions: 允许的文件后缀名列表，如 ['.jpg', '.png', '.gif']

    返回:
        布尔值，表示文件是否为有效图片
    """
    if allowed_extensions is None:
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']

    # 1. 检查文件后缀名
    file_name = os.path.basename(file.name)
    file_ext = os.path.splitext(file_name)[1].lower()

    if file_ext not in allowed_extensions:
        print(f"错误：不支持的文件后缀名: {file_ext}")
        return False

    # 2. 重置文件指针到开头
    file.seek(0)

    # 3. 使用imghdr模块检查图片类型（适用于常见格式）
    img_type = imghdr.what(file)
    if img_type is None:
        print("错误：无法识别的图片格式")
        return False

    # 4. 可选：使用filetype模块进行更准确的类型检查
    file.seek(0)
    kind = guess(file)
    if kind is None or kind.mime.split('/')[0] != 'image':
        print("错误：文件类型不是图片")
        return False

    # 5. 验证后缀名与实际类型是否一致（增强安全性）
    expected_ext = f".{kind.extension}"
    if file_ext != expected_ext:
        print(f"警告：文件后缀名({file_ext})与实际类型({expected_ext})不一致")
        # 可以选择是否允许这种情况，这里作为警告但继续处理

    return True


def upload_image(file: BinaryIO, upload_dir: str) -> Optional[str]:
    """
    上传图片到指定文件夹

    参数:
        file: 二进制文件对象
        upload_dir: 上传目标文件夹路径

    返回:
        保存后的文件路径，失败时返回None
    """
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    # 生成唯一文件名，避免覆盖
    file_name = os.path.basename(file.name)
    file_ext = os.path.splitext(file_name)[1]
    unique_name = f"{os.getpid()}_{os.urandom(4).hex()}{file_ext}"
    save_path = os.path.join(upload_dir, unique_name)

    try:
        # 再次检查文件类型（确保文件未被修改）
        if not is_valid_image(file):
            return None

        # 保存文件
        file.seek(0)
        with open(save_path, 'wb') as f:
            f.write(file.read())

        return save_path

    except Exception as e:
        print(f"上传失败: {e}")
        return None


def main():
    # 假设已有文件对象
    with open("qrcode.png", "rb") as f:
        valid = is_valid_image(f)
        if valid:
            save_path = upload_image(f, "uploads")
            print(f"图片已保存至: {save_path}")
        else:
            print("图片验证失败")

if __name__ == '__main__':
    main()