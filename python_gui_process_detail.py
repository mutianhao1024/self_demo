import re
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import os

# 关联的分类信息映射
CATEGORY_MAPPING = {
    'Dispensing Seasonings': {
        'Exempt Categories': 'Food and Food Products, Eating Establishments',
        'Sub1': 'Food and Food Ingredients',
        'Sub2': 'Specific Products',
        'Sub3': 'Grocery Items'
    },
    'Liver Capsules': {
        'Exempt Categories': 'Medical and Health-Related Products and Services',
        'Sub1': 'Grooming and Hygiene Products',
        'Sub2': "Products That Do Not Meet the Definition of 'Drug'",
        'Sub3': ''
    },
    'Details': {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products',
        'Sub1': 'Digital Products ',
        'Sub2': 'Digital Audio Works',
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    'Color Shifting Lipstick': {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    'Liquid Eyebrow Pencil': {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    'Thickened canvas waterproof household apron': {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    'Mascara ': {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    'Multi-Color Eyeshadow ': {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    'Bubble Sleeve Dresses Plaid': {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    'Solid Color Inside Threaded Vest ': {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    'Dual-ended Highlighter ': {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    "Children's U-shaped toothbrush": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': 'Toothbrushes',
        'Sub3': ''
    },
    "Waterproof and Sweatproof Dual-ended Eyeliner ": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    "Men's Portable Mint Mouthwash": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': 'Mouthwash',
        'Sub3': ''
    },
    "Camisole Sport Jumpsuit All-in-One ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "Cotton Socks ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Essential Clothing, Specified Thresholds',
        'Sub3': ''
    },
    "Multi-Perforated Multi-Cord Crossover Backless Gown Long ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "2-in-1 carplay": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': 'Digital Audio Visual Works ',
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Y2K Fashion Lace Splicing Camisole Tank Top ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "Seaside Vacation Slimming Camisole Dress Crushed Floral Dress ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "Irregular Coated Leather Waistband ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Waterproof Eyebrow Pencil ": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': 'Cosmetic Products and Makeup',
        'Sub3': ''
    },
    "High Waisted Ripped Women's Denim Shorts ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "Exercise Neck Bluetooth Headset": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Women's Carved Buckle Belt Vintage Embossed Belt": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Lung Capsules": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': " Products That Do Not Meet the Definition of 'Drug'",
        'Sub3': ''
    },
    "Unisex Loose T-Shirt ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': " Essential Clothing, Specified Thresholds",
        'Sub3': ''
    },
    "Smart Body Fat Scale ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Oral Whitening Toothpaste Probiotic SP-4": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': 'Toothpaste',
        'Sub3': ''
    },
    "Exercise Wrist Brace ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Sport or Recreational Equipment',
        'Sub3': ''
    },
    "Cotton Loose Sweatshirt ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Essential Clothing, Specified Thresholds',
        'Sub3': ''
    },
    "Men's new blue striped printed tie": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Women's Trench Coat": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Essential Clothing, Specified Thresholds',
        'Sub3': ''
    },
    "Vintage Metal Butterfly Belt Chain ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Scallops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Prepared Food ',
        'Sub2': 'Prepared Food Items Sold Without Eating Utensils Provided by Seller ',
        'Sub3': 'Meat or Seafood Products, Sold in an Unheated State by Weight or Volume as a Single Item'
    },
    "Gardening storage apron ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Vitamin Ceylon Cinnamon Extract Turmeric Drops B12 Cherry Supplement Drops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': 'Specific Products ',
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Salmon ": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Prepared Food ',
        'Sub2': 'Prepared Food Items Sold Without Eating Utensils Provided by Seller ',
        'Sub3': 'Meat or Seafood Products, Sold in an Unheated State by Weight or Volume as a Single Item'
    },
    "Coconut Flavored Anti-Yellowing Toothpaste": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': 'Toothpaste',
        'Sub3': ''
    },
    "Solid Color U-Neck T-Shirt ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Essential Clothing, Specified Thresholds',
        'Sub3': ''
    },
    "Automatic Counting Jump Rope ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Non-slip Yoga Mat ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing Accessories or Equipment',
        'Sub3': ''
    },
    "Blood Pressure Capsules ": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': " Products That Do Not Meet the Definition of 'Drug'",
        'Sub3': ''
    },
    "Strip Multi Fruit Flavor Mouthwash": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': " Mouthwash",
        'Sub3': ''
    },
    "King Crab ": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Prepared Food ',
        'Sub2': " Prepared Food Items Sold Without Eating Utensils Provided by Seller ",
        'Sub3': 'Meat or Seafood Products, Sold in an Unheated State by Weight or Volume as a Single Item'
    },
    "Kidney Tonic Tablets": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': " Products That Do Not Meet the Definition of 'Drug'",
        'Sub3': ''
    },
    "All-in-One Pet Vitamin Supplement Drops Protect Joints": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "B12 Cherry Supplement Drops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Men's Stretchy Skinny Chaps Denim Pants ": {
        'Exempt Categories': 'Clothing and Related Products and Services ',
        'Sub1': 'Clothing and Related Products ',
        'Sub2': 'Clothing',
        'Sub3': ''
    },
    "Portable small projector": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': 'Digital Audio Visual Works ',
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Bluetooth Music Duck Hat ": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': 'Digital Audio Visual Works ',
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Smart sports electronic watch detects blood pressure ": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': 'Digital Audio Visual Works ',
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Calcium Vitamin Drops for Pregnant Women": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Portable Baking Soda Fresh Toothpaste": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': " Toothpaste",
        'Sub3': ''
    },
    "Rechargeable Electric Toothbrush": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': " Toothbrushes",
        'Sub3': ''
    },
    "USB flash drive": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Products ",
        'Sub3': 'Distinction for Electronic Transfer'
    },
    "Multi-interface 4-in-1 USB flash drive": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Products ",
        'Sub3': 'Distinction for Electronic Transfer'
    },
    "Fruit Flavored Vitamin Supplement Gummies": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Candy'
    },
    "Pet Glucosamine Healthy Vitamin Supplement Drops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Bluetooth Headphones": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Audio Works ",
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Multivitamin Probiotic Gummies": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Candy'
    },
    "Probiotic Whitening Toothpaste ": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': " Toothpaste",
        'Sub3': ''
    },
    "Hawthorn Fruit Supplement Drops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Dental Products and Services ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Dietary Fiber Powder": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Grocery Items'
    },
    "Children's canned fruit": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Grocery Items'
    },
    "Vitamin B12 Folic Acid Supplement Drops": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Dietary Supplements and Vitamins'
    },
    "Bluetooth Music Needle Hat Lighting ": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Audio Works ",
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Essence Sunscreen Lotion": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Grooming and Hygiene Products ',
        'Sub2': " Sunscreen",
        'Sub3': ''
    },
    "Mixed Nutrition Nuts": {
        'Exempt Categories': 'Medical and Health-Related Products and Services ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Grocery Items'
    },
    "Small Travel Portable Stereo ": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Audio Works ",
        'Sub3': 'Sold to an End User With Rights for Permanent Use'
    },
    "Holiday Snack Pack": {
        'Exempt Categories': 'Food and Food Products, Eating Establishments ',
        'Sub1': 'Food and Food Ingredients ',
        'Sub2': " Specific Products ",
        'Sub3': 'Grocery Items'
    },
    "Video format conversion": {
        'Exempt Categories': 'Data Centers, Computers and Equipment, Computer Software and Cloud Computing, Digital Products ',
        'Sub1': 'Digital Products ',
        'Sub2': " Digital Products ",
        'Sub3': 'Streaming Video'
    }
}


def extract_state_and_postcode(address):
    """
    从地址中提取州(State)和邮编(Ship To Zip)
    示例： "... 36853 Dadeville, AL, United States"
    返回：("AL", "36853")
    """
    try:
        # 提取邮编（五位或带连字符的九位）
        post_code_match = re.search(r'(\d{5}(?:-\d{4})?)', address)
        post_code = post_code_match.group(1) if post_code_match else ''

        # 提取州（逗号后跟两个大写字母）
        state_match = re.search(r',\s*([A-Z]{2})\s*,\s*United States', address)
        state = state_match.group(1) if state_match else ''
        return state, post_code
    except:
        return '', ''

def process_file(filepath):
    try:
        df = pd.read_excel(filepath)

        # 插入分类列在最前面
        df.insert(0, 'Sub3', '')
        df.insert(0, 'Sub2', '')
        df.insert(0, 'Sub1', '')
        df.insert(0, 'Exempt Categories', '')

        # 添加 Provider 列
        df['Provider'] = 'nocera.shop'

        # 添加 State 和 Ship To Zip 列（默认空）
        df['State'] = ''
        df['Ship To Zip'] = ''

        # 遍历填充分类信息和州、邮编
        for i, row in df.iterrows():
            detail = str(row.get('Details', '')).strip()
            if detail in CATEGORY_MAPPING:
                mapping = CATEGORY_MAPPING[detail]
                df.at[i, 'Exempt Categories'] = mapping.get('Exempt Categories', '')
                df.at[i, 'Sub1'] = mapping.get('Sub1', '')
                df.at[i, 'Sub2'] = mapping.get('Sub2', '')
                df.at[i, 'Sub3'] = mapping.get('Sub3', '')

            # 提取地址中的州和邮编
            address = str(row.get('Shopper Billing Address', '')).strip()
            state, post_code = extract_state_and_postcode(address)
            df.at[i, 'State'] = state
            df.at[i, 'Ship To Zip'] = post_code

        # 保存输出文件
        output_path = os.path.splitext(filepath)[0] + "_with_categories.xlsx"
        df.to_excel(output_path, index=False)

        messagebox.showinfo("处理完成", f"处理成功，保存为：\n{output_path}")
    except Exception as e:
        messagebox.showerror("错误", str(e))

def open_file():
    filepath = filedialog.askopenfilename(
        title="选择 Excel 文件",
        filetypes=[("Excel 文件", "*.xlsx *.xls")]
    )
    if filepath:
        process_file(filepath)

# GUI 主窗口
root = tk.Tk()
root.title("Excel分类信息插入工具")
root.geometry("360x160")

label = tk.Label(root, text="点击下方按钮选择Excel文件：")
label.pack(pady=20)

btn = tk.Button(root, text="选择并处理Excel", command=open_file, padx=12, pady=6)
btn.pack()

root.mainloop()