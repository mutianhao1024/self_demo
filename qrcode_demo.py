import qrcode

def generate_qr_code(data, file_path):
    # 创建 QRCode 对象
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    # 添加数据到 QRCode 对象
    qr.add_data(data)
    qr.make(fit=True)
    # 创建二维码图片
    img = qr.make_image(fill_color="black", back_color="white")
    # 保存二维码图片
    img.save(file_path)
    print(f"二维码已生成，保存路径: {file_path}")

if __name__ == "__main__":
    # 要编码的数据
    data = "https://blog.csdn.net/Angry_Mills/article/details/136154566"
    # 保存二维码图片的路径
    file_path = "qrcode.png"
    generate_qr_code(data, file_path)