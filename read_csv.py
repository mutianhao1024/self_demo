# import pandas as pd
# from datetime import datetime, timedelta
#
# # 读取 Excel 文件（替换为你的路径）
# df = pd.read_excel("1.xlsx")
#
# # 统一列名格式（建议先打印 df.columns 看一下）
# df.columns = [c.strip().replace(' ', '_') for c in df.columns]
# print(df.columns)
#
# # 转换日期列为 datetime（假设 Account_Creation_Date 是时间字段）
# df['datetime'] = pd.to_datetime(df['Creation_Date'])
#
# # 筛选昨天的数据
# yesterday = (datetime.now() - timedelta(days=1)).date()
# df_yesterday = df[df['datetime'].dt.date == yesterday]
#
# # 标记成功与否
# df_yesterday['is_success'] = df_yesterday['Status'] == 'SettledBulk'
#
# # 衍生 5 分钟时间桶（用于失败去重）
# df_yesterday['time_bucket'] = df_yesterday['datetime'].dt.floor('5min')
#
# # 构建分组 key（用于失败去重）
# def build_group_key(row):
#     return f"{row['Merchant_Reference']}_{row['Payment_Method']}_{row['time_bucket']}"
#
# df_yesterday['group_key'] = df_yesterday.apply(build_group_key, axis=1)
#
# # 成功数据直接保留
# success_df = df_yesterday[df_yesterday['is_success']]
#
# # 非成功状态需要按 group_key 去重（每 5 分钟算 1 次失败）
# non_success_df = df_yesterday[~df_yesterday['is_success']].drop_duplicates(subset=['group_key', 'Status'])
#
# # 合并两类数据
# final_df = pd.concat([success_df, non_success_df], ignore_index=True)
#
# # 统计每种状态的比例
# total = len(final_df)
# status_counts = final_df['Status'].value_counts()
# status_ratios = (status_counts / total).to_dict()
#
# # 打印结果
# print("【昨日支付状态占比】")
# for status in ['SettledBulk', 'Refused', 'SettleScheduled', 'Cancelled', 'RefundedBulk']:
#     ratio = status_ratios.get(status, 0)
#     print(f"{status}: {ratio:.2%}")


import pandas as pd


def print_unique_details(file_path):
    # 定义列的数据类型
    dtype_dict = {
        45: str,
        55: str,
        56: str,
        58: str,
        60: str
    }
    # 读取CSV文件，并指定数据类型
    df = pd.read_csv(file_path, dtype=dtype_dict)

    # 打印所有的列名
    # print(df.columns)
    # print(len(df.columns))

    # 对半切割数据
    half_index = len(df) // 8
    df_half = df.iloc[:half_index]

    # 获取Details列所有不同的数据
    # unique_details = df_half['Record Type'].unique()
    # unique_currency = df_half['Payment Currency'].unique()

    # 打印结果
    # for detail in unique_details:
    #     print(detail)
    # print("**********")
    # for currency in unique_currency:
    #     print(currency)

    return df_half


if __name__ == "__main__":
    file_path = "half_file.csv"  # 替换为你的Excel文件路径
    half_df = print_unique_details(file_path)
    # 如果需要将切割后的数据保存为新的CSV文件
    half_df.to_csv('half_file1.csv', index=False)