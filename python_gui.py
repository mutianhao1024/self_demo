import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re
import os

def extract_state(address):
    if pd.isna(address):
        return ''
    # 提取两个大写字母的州缩写，例如 OR, CA, NY
    match = re.search(r',\s*([A-Z]{2})\b', address)
    return match.group(1) if match else ''

def process_file(filepath):
    try:
        df = pd.read_excel(filepath)

        # 提取州信息
        df['Shopper'] = df['Shopper Billing Address'].apply(extract_state)

        # 将 'Shopper' 列移动到第3列（即插入到 C 列）
        cols = list(df.columns)
        shopper_index = cols.index('Shopper')
        cols.insert(2, cols.pop(shopper_index))  # 把 'Shopper' 移到第3个位置
        df = df[cols]

        # 保存新文件
        output_path = os.path.splitext(filepath)[0] + "_with_shopper.xlsx"
        df.to_excel(output_path, index=False)

        messagebox.showinfo("完成", f"处理完成，文件已保存为：\n{output_path}")
    except Exception as e:
        messagebox.showerror("错误", str(e))

def open_file():
    filepath = filedialog.askopenfilename(
        title="选择 Excel 文件",
        filetypes=[("Excel 文件", "*.xlsx *.xls")]
    )
    if filepath:
        process_file(filepath)

# 创建 GUI 界面
root = tk.Tk()
root.title("提取州字段 - Excel工具")
root.geometry("300x150")

btn = tk.Button(root, text="选择并处理Excel文件", command=open_file, padx=10, pady=5)
btn.pack(pady=40)

root.mainloop()
