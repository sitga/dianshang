import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# 设置随机种子保证可复现
np.random.seed(42)
random.seed(42)

# 配置参数
NUM_ORDERS = 5000  # 总订单数
NUM_USERS = 500     # 用户数
START_DATE = datetime(2024, 1, 1)  # 开始日期
END_DATE = datetime(2024, 3, 31)   # 结束日期

# 商品类别
CATEGORIES = ['电子产品', '服装鞋帽', '食品饮料', '家居用品', '美妆护肤', '母婴用品', '运动户外', '图书音像']

# 生成订单ID
order_ids = [f'ORD{i:06d}' for i in range(1, NUM_ORDERS + 1)]

# 生成用户ID（部分用户会重复购买）
user_ids = [f'USER{random.randint(1, NUM_USERS):04d}' for _ in range(NUM_ORDERS)]

# 生成支付金额（包含一些异常值）
payment_amounts = []
for _ in range(NUM_ORDERS):
    # 主要分布在10-500元之间
    amt = np.random.normal(loc=150, scale=100)
    amt = max(10, min(amt, 1000))  # 限制在合理范围
    payment_amounts.append(round(amt, 2))

# 手动添加一些异常值（负数、零、极端值）
for i in random.sample(range(NUM_ORDERS), 50):
    if random.random() < 0.3:
        payment_amounts[i] = -random.uniform(1, 100)  # 负数
    elif random.random() < 0.5:
        payment_amounts[i] = 0  # 零值
    else:
        payment_amounts[i] = random.uniform(10000, 50000)  # 极端值

# 生成支付时间
date_range = (END_DATE - START_DATE).days
payment_times = []
for _ in range(NUM_ORDERS):
    days_offset = random.randint(0, date_range)
    hours_offset = random.randint(0, 23)
    minutes_offset = random.randint(0, 59)
    pay_time = START_DATE + timedelta(days=days_offset, hours=hours_offset, minutes=minutes_offset)
    payment_times.append(pay_time)

# 手动添加一些错误格式的时间字符串（用于测试清洗）
for i in random.sample(range(NUM_ORDERS), 30):
    if random.random() < 0.5:
        payment_times[i] = '2024/13/01'  # 错误月份
    else:
        payment_times[i] = 'invalid_date'  # 无效日期

# 生成商品类别
categories = [random.choice(CATEGORIES) for _ in range(NUM_ORDERS)]

# 手动添加一些缺失值
for i in random.sample(range(NUM_ORDERS), 80):
    if random.random() < 0.25:
        user_ids[i] = None  # 用户ID缺失
    elif random.random() < 0.5:
        payment_times[i] = None  # 支付时间缺失
    else:
        categories[i] = None  # 商品类别缺失

# 创建DataFrame
df = pd.DataFrame({
    '订单ID': order_ids,
    '用户ID': user_ids,
    '支付金额': payment_amounts,
    '支付时间': payment_times,
    '商品类别': categories
})

# 添加一些重复数据
duplicates = df.sample(n=100, random_state=42)
df = pd.concat([df, duplicates], ignore_index=True)

# 打乱数据顺序
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# 保存为CSV和Excel
df.to_csv('ecommerce_orders.csv', index=False, encoding='utf-8-sig')
df.to_excel('ecommerce_orders.xlsx', index=False)

print(f"数据集已生成，共{len(df)}条记录（含重复值）")
print(f"字段列表: {df.columns.tolist()}")
print("文件已保存: ecommerce_orders.csv, ecommerce_orders.xlsx")