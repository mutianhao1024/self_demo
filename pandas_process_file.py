import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
# 需要 pip install openpyxl

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据，假设数据存为 data.csv，需根据实际列名调整
df = pd.read_excel('宠物视频行业合作企业.xlsx')

# 1. 会员级别分布可视化（柱状图）
level_counts = df['会员级别'].value_counts()
plt.figure(figsize=(8, 5))
sns.barplot(x=level_counts.index, y=level_counts.values)
plt.title('会员级别分布')
plt.xlabel('会员级别')
plt.ylabel('企业数量')
plt.show()

# 2. 不同会员级别与月均收邮的关系（箱线图，看分布）
plt.figure(figsize=(8, 5))
sns.boxplot(x='会员级别', y='月均收邮', data=df)
plt.title('不同会员级别月均收邮分布')
plt.show()

# 3. 月均活跃买家访问量与曝光量的关系（散点图，看相关性）
plt.figure(figsize=(8, 5))
sns.scatterplot(x='月均活跃买家访问量', y='月均活跃买家曝光量', data=df)
plt.title('月均活跃买家访问量与曝光量关联')
plt.show()

# 4. 主打数量、产品总数按会员级别对比（分组柱状图，简单示例）
agg_df = df.groupby('会员级别')[['主打数量', '产品总数']].mean().reset_index()
plt.figure(figsize=(10, 6))
x = range(len(agg_df['会员级别']))
width = 0.35
plt.bar([i - width / 2 for i in x], agg_df['主打数量'], width, label='主打数量均值')
plt.bar([i + width / 2 for i in x], agg_df['产品总数'], width, label='产品总数均值')
plt.xticks(x, agg_df['会员级别'])
plt.title('不同会员级别主打数量与产品总数均值对比')
plt.xlabel('会员级别')
plt.ylabel('数量')
plt.legend()
plt.show()
