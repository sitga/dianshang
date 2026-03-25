import pandas as pd
import numpy as np

def load_and_clean_data(file_path='ecommerce_orders.csv'):
    """
    加载并清洗电商订单数据
    
    清洗步骤：
    1. 加载数据
    2. 处理重复值
    3. 处理缺失值
    4. 处理异常支付金额（≤0或极端值）
    5. 转换时间格式
    6. 数据类型转换
    
    返回:
    cleaned_df: 清洗后的DataFrame
    cleaning_report: 清洗报告字典
    """
    # 1. 加载数据
    df = pd.read_csv(file_path, encoding='utf-8-sig')
    original_count = len(df)
    cleaning_report = {
        '原始数据量': original_count,
        '处理步骤': []
    }
    
    print("="*60)
    print("数据清洗开始...")
    print("="*60)
    
    # 2. 处理重复值
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        df = df.drop_duplicates()
        cleaning_report['处理步骤'].append(f"删除重复值: {duplicate_count}条")
        print(f"删除重复值: {duplicate_count}条")
    
    # 3. 处理缺失值
    missing_before = df.isnull().any(axis=1).sum()
    # 删除关键字段缺失的记录
    df = df.dropna(subset=['订单ID', '用户ID', '支付时间', '商品类别'])
    # 支付金额为0的用均值填充（但后面会过滤≤0的）
    df['支付金额'] = df['支付金额'].fillna(df['支付金额'].mean())
    missing_after = df.isnull().any(axis=1).sum()
    cleaning_report['处理步骤'].append(f"处理缺失值: 移除{missing_before - missing_after}条含缺失值的记录")
    print(f"处理缺失值: 移除{missing_before - missing_after}条含缺失值的记录")
    
    # 4. 处理异常支付金额
    # 4.1 删除≤0的金额
    invalid_amount_count = len(df[df['支付金额'] <= 0])
    df = df[df['支付金额'] > 0]
    cleaning_report['处理步骤'].append(f"删除支付金额≤0的记录: {invalid_amount_count}条")
    print(f"删除支付金额≤0的记录: {invalid_amount_count}条")
    
    # 4.2 使用3σ原则处理极端值
    mean_amount = df['支付金额'].mean()
    std_amount = df['支付金额'].std()
    upper_bound = mean_amount + 3 * std_amount
    extreme_count = len(df[df['支付金额'] > upper_bound])
    df = df[df['支付金额'] <= upper_bound]
    cleaning_report['处理步骤'].append(f"删除极端异常值（3σ原则）: {extreme_count}条")
    print(f"删除极端异常值（3σ原则）: {extreme_count}条")
    
    # 5. 转换时间格式
    def parse_datetime(time_str):
        if pd.isna(time_str):
            return pd.NaT
        try:
            # 尝试多种格式解析
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M', '%Y-%m-%d', '%Y/%m/%d']:
                try:
                    return pd.to_datetime(time_str, format=fmt)
                except:
                    continue
            return pd.to_datetime(time_str)  # 自动解析
        except:
            return pd.NaT
    
    df['支付时间'] = df['支付时间'].apply(parse_datetime)
    invalid_time_count = df['支付时间'].isna().sum()
    df = df.dropna(subset=['支付时间'])
    cleaning_report['处理步骤'].append(f"删除无效时间格式记录: {invalid_time_count}条")
    print(f"删除无效时间格式记录: {invalid_time_count}条")
    
    # 6. 数据类型转换
    df['订单ID'] = df['订单ID'].astype(str)
    df['用户ID'] = df['用户ID'].astype(str)
    df['支付金额'] = df['支付金额'].astype(float)
    df['商品类别'] = df['商品类别'].astype(str)
    
    # 添加日期维度用于后续分析
    df['支付日期'] = df['支付时间'].dt.date
    df['支付月份'] = df['支付时间'].dt.to_period('M')
    df['支付星期'] = df['支付时间'].dt.day_name()
    
    cleaning_report['清洗后数据量'] = len(df)
    cleaning_report['数据清洗率'] = f"{(len(df)/original_count*100):.2f}%"
    
    print("="*60)
    print("数据清洗完成！")
    print(f"原始数据量: {original_count}条")
    print(f"清洗后数据量: {len(df)}条")
    print(f"数据清洗率: {(len(df)/original_count*100):.2f}%")
    print("="*60)
    
    return df, cleaning_report

def print_data_info(df):
    """打印数据集基本信息"""
    print("\n" + "="*60)
    print("清洗后数据集信息")
    print("="*60)
    print(f"数据形状: {df.shape}")
    print("\n字段类型:")
    print(df.dtypes)
    print("\n缺失值情况:")
    print(df.isnull().sum())
    print("\n支付金额统计:")
    print(df['支付金额'].describe().round(2))
    print("\n商品类别分布:")
    print(df['商品类别'].value_counts())
    print("\n时间范围:")
    print(f"从 {df['支付时间'].min()} 到 {df['支付时间'].max()}")
    print("="*60)

if __name__ == "__main__":
    cleaned_df, report = load_and_clean_data()
    print_data_info(cleaned_df)
    cleaned_df.to_csv('cleaned_ecommerce_orders.csv', index=False, encoding='utf-8-sig')
    print("\n清洗后数据已保存为: cleaned_ecommerce_orders.csv")