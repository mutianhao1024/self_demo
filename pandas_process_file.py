import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np  # 导入 numpy 用于处理 NaN

# 需要 pip install openpyxl

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据，假设数据存为 data.csv，需根据实际列名调整
try:
    # 确保读取的是正确的 Excel 文件名
    df = pd.read_excel('宠物视频行业合作企业.xlsx')
    print("数据读取成功。")
except FileNotFoundError:
    print("错误：'宠物视频行业合作企业.xlsx' 文件未找到。请确保文件在正确的路径下。")
    exit()  # 如果文件未找到，退出程序

# --- 关键修改 1：将 '会员级别' 列转换为字符串类型 ---
# 这一步确保 seaborn 将 '会员级别' 视为分类数据处理，而不是数值数据
df['会员级别'] = df['会员级别'].astype(str)
print("会员级别列已转换为字符串类型。")


# --- 关键修改 2：处理 '月均收邮' 列，将其从范围字符串转换为数值中点 ---
def parse_monthly_mail_income(value):
    """
    将月均收邮的范围字符串（如"41-50"）转换为数值中点。
    如果是非范围的单个数字，也尝试转换。
    """
    if pd.isna(value) or value == '':  # 处理空值
        return np.nan

    value_str = str(value).strip()  # 确保是字符串并去除空白
    if '-' in value_str:
        try:
            lower, upper = map(float, value_str.split('-'))
            return (lower + upper) / 2
        except ValueError:
            return np.nan  # 如果转换失败，返回 NaN
    else:
        try:
            return float(value_str)  # 尝试直接转换为浮点数
        except ValueError:
            return np.nan  # 如果转换失败，返回 NaN


# 应用转换函数到 '月均收邮' 列
df['月均收邮_数值'] = df['月均收邮'].apply(parse_monthly_mail_income)
print("月均收邮列已转换为数值中点，并存储在新列 '月均收邮_数值' 中。")

# --- 新增关键修改：将 '主打数量' 和 '产品总数' 转换为数值类型 ---
# errors='coerce' 会将无法转换为数字的值替换为 NaN
df['主打数量'] = pd.to_numeric(df['主打数量'], errors='coerce')
df['产品总数'] = pd.to_numeric(df['产品总数'], errors='coerce')
print("主打数量和产品总数列已转换为数值类型。")

# 过滤掉无法转换为数值的行，以避免绘图错误
# 现在需要同时考虑 '月均收邮_数值', '主打数量', '产品总数'
df_cleaned = df.dropna(subset=['月均收邮_数值', '主打数量', '产品总数']).copy()
print(f"清洗后数据行数: {len(df_cleaned)} (原数据行数: {len(df)})")

# 1. 会员级别分布可视化（柱状图）
print("\n正在生成：会员级别分布柱状图...")
# 确保 level_counts 仅包含清洗后的数据中的会员级别
level_counts = df_cleaned['会员级别'].value_counts().sort_index()
plt.figure(figsize=(8, 5))
sns.barplot(x=level_counts.index, y=level_counts.values, palette='viridis')
plt.title('会员级别分布')
plt.xlabel('会员级别')
plt.ylabel('企业数量')
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
print("会员级别分布柱状图生成完毕。")

# 2. 不同会员级别与月均收邮的关系（箱线图，看分布）
print("\n正在生成：不同会员级别月均收邮分布箱线图...")
plt.figure(figsize=(10, 6))
# 使用新创建的数值列 '月均收邮_数值'
sns.boxplot(x='会员级别', y='月均收邮_数值', data=df_cleaned, palette='pastel')
plt.title('不同会员级别月均收邮分布')
plt.xlabel('会员级别')
plt.ylabel('月均收邮 (中点值)')  # 修改 Y 轴标签以反映数据处理
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
print("不同会员级别月均收邮分布箱线图生成完毕。")

# 3. 月均活跃买家访问量与曝光量的关系（散点图，看相关性）
print("\n正在生成：月均活跃买家访问量与曝光量关联散点图...")
plt.figure(figsize=(10, 6))
sns.scatterplot(x='月均活跃买家访问量', y='月均活跃买家曝光量', data=df_cleaned, hue='会员级别', style='会员级别',
                s=100, alpha=0.7)
plt.title('月均活跃买家访问量与曝光量关联')
plt.xlabel('月均活跃买家访问量')
plt.ylabel('月均活跃买家曝光量')
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
print("月均活跃买家访问量与曝光量关联散点图生成完毕。")

# 4. 主打数量、产品总数按会员级别对比（分组柱状图，简单示例）
print("\n正在生成：不同会员级别主打数量与产品总数均值对比柱状图...")
# 确保分组和计算均值的数据来自清洗后的 df_cleaned
# 现在 '主打数量' 和 '产品总数' 已经是数值类型，可以正确计算均值
agg_df = df_cleaned.groupby('会员级别')[['主打数量', '产品总数']].mean().reset_index()
plt.figure(figsize=(12, 7))
agg_df_melted = agg_df.melt(id_vars='会员级别', var_name='指标', value_name='均值')
sns.barplot(x='会员级别', y='均值', hue='指标', data=agg_df_melted, palette='muted')

plt.title('不同会员级别主打数量与产品总数均值对比')
plt.xlabel('会员级别')
plt.ylabel('数量均值')
plt.legend(title='指标')
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()
print("不同会员级别主打数量与产品总数均值对比柱状图生成完毕。")

print("\n所有图表生成完毕。")
