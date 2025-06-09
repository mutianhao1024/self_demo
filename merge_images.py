from PIL import Image


def merge_images_vertically(image1, image2, output_path, padding=20):
    """
    将两张图片上下排列合并成一张图片

    参数:
        image1: 第一张图片对象 (Image.Image)
        image2: 第二张图片对象 (Image.Image)
        output_path: 输出图片路径
        padding: 图片之间的 padding 距离
        font_size: 说明文字的字体大小
    """
    try:
        # 获取两张图片的尺寸
        width1, height1 = image1.size
        width2, height2 = image2.size

        # 确定合并后图片的宽度（取两张图片中较宽的宽度）
        max_width = max(width1, width2)

        # 计算合并后图片的高度
        total_height = height1 + height2 + padding

        # 创建新的空白图片
        merged_img = Image.new('RGB', (max_width, total_height), (255, 255, 255))

        # 计算第一张图片的粘贴位置（水平居中）
        x1 = (max_width - width1) // 2
        merged_img.paste(image1, (x1, 0))

        # 计算第二张图片的粘贴位置（水平居中，第一张图片下方加上padding）
        x2 = (max_width - width2) // 2
        merged_img.paste(image2, (x2, height1 + padding))

        # 保存合并后的图片
        merged_img.save(output_path)
        print(f"图片合并成功，已保存至: {output_path}")
        return True

    except Exception as e:
        print(f"图片合并失败: {e}")
        return False


def smart_resize_image(image, max_width, max_height):
    """智能调整图片尺寸，保持宽高比"""
    if not isinstance(image, Image.Image):
        raise TypeError("传入的不是Image对象")

    width, height = image.size
    ratio = min(max_width / width, max_height / height)

    if ratio < 1:
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        return image.resize((new_width, new_height), Image.LANCZOS)
    return image


def merge_images_with_resize(image1_path, image2_path, output_path, max_width=800, max_height=600, padding=20):
    """
    智能调整图片尺寸后上下合并，避免输出图片过大
    """
    try:
        # 打开图片文件，获取Image对象
        img1 = Image.open(image1_path)
        img2 = Image.open(image2_path)

        # 智能调整图片尺寸
        img1_resized = smart_resize_image(img1, max_width, max_height // 2)
        img2_resized = smart_resize_image(img2, max_width, max_height // 2)

        # 调用基本合并函数
        return merge_images_vertically(
            img1_resized,
            img2_resized,
            output_path,
            padding,
        )

    except Exception as e:
        print(f"带尺寸调整的图片合并失败: {e}")
        return False


# 使用示例
if __name__ == "__main__":
    image1_path = "123.png"  # 第一张图片路径
    image2_path = "456.png"  # 第二张图片路径
    output_path = "merged_image.jpg"  # 输出图片路径

    # 智能调整尺寸后合并
    merge_images_with_resize(image1_path, image2_path, output_path, max_width=1000)
