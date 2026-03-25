import pandas as pd
import numpy as np
from data_cleaning import load_and_clean_data

def analyze_time_dimension(df):
    """
    时间维度分析：统计每日总成交额及环比增长率
    """
    print("\n" + "="*60)
    print("时间维度分析 - 每日成交额及环比增长率")
    print("="*60)
    
    # 按日期分组统计每日成交额
    daily_sales = df.groupby('支付日期')['支付金额'].sum().reset_index()
    daily_sales.columns = ['日期', '当日成交额']
    
    # 计算环比增长率: 环比 = (当日成交额 - 上一日成交额) / 上一日成交额 × 100%
    daily_sales['上一日成交额'] = daily_sales['当日成交额'].shift(1)
    daily_sales['环比增长率(%)'] = ((daily_sales['当日成交额'] - daily_sales['上一日成交额']) / daily_sales['上一日成交额'] * 100).round(2)
    
    # 填充第一天的环比（无数据）
    daily_sales.loc[0, '环比增长率(%)'] = 0
    
    # 格式优化
    daily_sales['当日成交额'] = daily_sales['当日成交额'].round(2)
    daily_sales['上一日成交额'] = daily_sales['上一日成交额'].round(2)
    
    # 重新排序列
    daily_sales = daily_sales[['日期', '当日成交额', '上一日成交额', '环比增长率(%)']]
    
    print(f"统计周期: {daily_sales['日期'].iloc[0]} 至 {daily_sales['日期'].iloc[-1]}")
    print(f"总成交额: {daily_sales['当日成交额'].sum():.2f} 元")
    print(f"日均成交额: {daily_sales['当日成交额'].mean():.2f} 元")
    print(f"最高日成交额: {daily_sales['当日成交额'].max():.2f} 元 ({daily_sales.loc[daily_sales['当日成交额'].idxmax(), '日期']})")
    print(f"最低日成交额: {daily_sales['当日成交额'].min():.2f} 元 ({daily_sales.loc[daily_sales['当日成交额'].idxmin(), '日期']})")
    print("-"*60)
    print("每日成交额明细（前10天）:")
    print(daily_sales.head(10).to_string(index=False))
    
    return daily_sales

def analyze_category_dimension(df):
    """
    品类维度分析：统计各商品类别总成交额及占比
    """
    print("\n" + "="*60)
    print("品类维度分析 - 各商品类别成交额及占比")
    print("="*60)
    
    # 按商品类别分组统计
    category_sales = df.groupby('商品类别')['支付金额'].agg(['sum', 'count']).reset_index()
    category_sales.columns = ['商品类别', '总成交额', '订单数量']
    
    # 计算占比
    total_sales = category_sales['总成交额'].sum()
    category_sales['成交额占比(%)'] = (category_sales['总成交额'] / total_sales * 100).round(2)
    category_sales['订单占比(%)'] = (category_sales['订单数量'] / category_sales['订单数量'].sum() * 100).round(2)
    
    # 按占比从高到低排序
    category_sales = category_sales.sort_values('成交额占比(%)', ascending=False).reset_index(drop=True)
    
    # 格式优化
    category_sales['总成交额'] = category_sales['总成交额'].round(2)
    category_sales['平均客单价'] = (category_sales['总成交额'] / category_sales['订单数量']).round(2)
    
    print(f"商品类别总数: {len(category_sales)} 个")
    print(f"总成交额: {total_sales:.2f} 元")
    print("-"*60)
    print("品类销售明细:")
    print(category_sales[['商品类别', '总成交额', '订单数量', '平均客单价', '成交额占比(%)']].to_string(index=False))
    
    # 找出头部品类
    top3_categories = category_sales.head(3)['商品类别'].tolist()
    top3_percentage = category_sales.head(3)['成交额占比(%)'].sum()
    print(f"\n头部3个品类（{', '.join(top3_categories)}）贡献了 {top3_percentage:.2f}% 的成交额")
    
    return category_sales

def analyze_user_dimension(df, high_spender_threshold=500):
    """
    用户维度分析：高消费用户统计及占比
    high_spender_threshold: 高消费用户门槛（累计支付金额≥此值）
    """
    print("\n" + "="*60)
    print(f"用户维度分析 - 高消费用户统计（门槛: {high_spender_threshold}元）")
    print("="*60)
    
    # 按用户分组统计累计消费
    user_spending = df.groupby('用户ID')['支付金额'].agg(['sum', 'count']).reset_index()
    user_spending.columns = ['用户ID', '累计消费金额', '订单数量']
    
    # 识别高消费用户
    high_spenders = user_spending[user_spending['累计消费金额'] >= high_spender_threshold]
    
    total_users = len(user_spending)
    high_spender_count = len(high_spenders)
    high_spender_ratio = high_spender_count / total_users * 100
    
    # 统计消费金额分布
    high_spender_total = high_spenders['累计消费金额'].sum()
    all_user_total = user_spending['累计消费金额'].sum()
    high_spender_amount_ratio = high_spender_total / all_user_total * 100
    
    print(f"总用户数: {total_users} 人")
    print(f"总订单数: {len(df)} 单")
    print(f"高消费用户数: {high_spender_count} 人")
    print(f"高消费用户占比: {high_spender_ratio:.2f}%")
    print(f"高消费用户累计消费: {high_spender_total:.2f} 元")
    print(f"高消费用户贡献成交额占比: {high_spender_amount_ratio:.2f}%")
    print(f"用户人均消费: {(all_user_total/total_users):.2f} 元")
    print(f"高消费用户人均消费: {(high_spender_total/high_spender_count) if high_spender_count > 0 else 0:.2f} 元")
    print(f"用户人均订单数: {(len(df)/total_users):.2f} 单")
    
    # 消费区间分布
    print("\n用户消费区间分布:")
    bins = [0, 100, 300, 500, 1000, float('inf')]
    labels = ['0-100元', '100-300元', '300-500元', '500-1000元', '1000元以上']
    user_spending['消费区间'] = pd.cut(user_spending['累计消费金额'], bins=bins, labels=labels)
    distribution = user_spending['消费区间'].value_counts().reindex(labels)
    distribution_pct = (distribution / total_users * 100).round(2)
    for interval, count, pct in zip(distribution.index, distribution.values, distribution_pct.values):
        print(f"  {interval}: {count}人 ({pct}%)")
    
    user_stats = {
        '总用户数': total_users,
        '高消费用户数': high_spender_count,
        '高消费用户占比(%)': round(high_spender_ratio, 2),
        '高消费用户累计消费': round(high_spender_total, 2),
        '高消费用户成交额占比(%)': round(high_spender_amount_ratio, 2),
        '用户人均消费': round(all_user_total/total_users, 2),
        '高消费用户人均消费': round(high_spender_total/high_spender_count if high_spender_count > 0 else 0, 2),
        '消费区间分布': distribution.to_dict(),
        '用户消费详情': user_spending
    }
    
    return user_stats

if __name__ == "__main__":
    # 加载清洗后的数据
    cleaned_df, _ = load_and_clean_data()
    
    # 执行各项分析
    daily_sales = analyze_time_dimension(cleaned_df)
    category_sales = analyze_category_dimension(cleaned_df)
    user_stats = analyze_user_dimension(cleaned_df, high_spender_threshold=500)
    
    # 保存分析结果
    daily_sales.to_csv('daily_sales_analysis.csv', index=False, encoding='utf-8-sig')
    category_sales.to_csv('category_sales_analysis.csv', index=False, encoding='utf-8-sig')
    
    print("\n" + "="*60)
    print("分析结果已保存:")
    print("- daily_sales_analysis.csv: 每日成交额及环比分析")
    print("- category_sales_analysis.csv: 品类销售分析")
    print("="*60)