#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
电商订单数据分析全流程脚本
================================================
功能描述：
    基于电商订单数据集开展全流程数据分析
    包含数据清洗、统计计算、可视化展示全环节

核心统计指标：
    1. 时间维度：每日总成交额 + 环比增长率
    2. 品类维度：各商品类别总成交额及占比
    3. 用户维度：高消费用户统计及占比

可视化图表：
    1. 每日成交额：折线图 + 柱状图组合
    2. 每日环比增长率：折线图
    3. 商品类别成交额占比：饼图
    4. 高消费用户占比：环形饼图 + 柱状图

作者：数据分析助手
版本：v1.0
日期：2024
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
import random
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ==================== 配置区域 ====================
# Matplotlib中文显示配置
def setup_chinese_font():
    """配置Matplotlib中文显示"""
    font_path = 'C:/Windows/Fonts/simsun.ttc'
    try:
        font_manager.fontManager.addfont(font_path)
        plt.rcParams['font.sans-serif'] = ['SimSun', 'DejaVu Sans']
    except:
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['font.size'] = 10
    plt.rcParams['figure.dpi'] = 100

# 配色方案
COLORS = {
    'primary': '#1f77b4', 'secondary': '#ff7f0e', 'success': '#2ca02c',
    'danger': '#d62728', 'warning': '#ffc107', 'info': '#17a2b8',
    'light': '#f8f9fa', 'dark': '#343a40'
}

CATEGORY_COLORS = [
    '#e6194B', '#3cb44b', '#ffe119', '#4363d8', '#f58231',
    '#911eb4', '#42d4f4', '#f032e6', '#bfef45', '#fabebe'
]

# ==================== 步骤1：数据生成 ====================
def generate_sample_data(file_path='ecommerce_orders.csv', num_orders=5000):
    """生成模拟电商订单数据集"""
    np.random.seed(42)
    random.seed(42)
    
    num_users = 500
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 3, 31)
    categories = ['电子产品', '服装鞋帽', '食品饮料', '家居用品', 
                  '美妆护肤', '母婴用品', '运动户外', '图书音像']
    
    # 生成订单ID
    order_ids = ['ORD{:06d}'.format(i) for i in range(1, num_orders + 1)]
    
    # 生成用户ID
    user_ids = ['USER{:04d}'.format(random.randint(1, num_users)) for _ in range(num_orders)]
    
    # 生成支付金额（含异常值）
    payment_amounts = []
    for _ in range(num_orders):
        amt = np.random.normal(loc=150, scale=100)
        amt = max(10, min(amt, 1000))
        payment_amounts.append(round(amt, 2))
    
    # 添加异常值
    for i in random.sample(range(num_orders), 50):
        if random.random() < 0.3:
            payment_amounts[i] = -random.uniform(1, 100)
        elif random.random() < 0.5:
            payment_amounts[i] = 0
        else:
            payment_amounts[i] = random.uniform(10000, 50000)
    
    # 生成支付时间
    date_range = (end_date - start_date).days
    payment_times = []
    for _ in range(num_orders):
        days_offset = random.randint(0, date_range)
        hours_offset = random.randint(0, 23)
        minutes_offset = random.randint(0, 59)
        pay_time = start_date + timedelta(days=days_offset, hours=hours_offset, minutes=minutes_offset)
        payment_times.append(pay_time)
    
    # 添加错误时间格式
    for i in random.sample(range(num_orders), 30):
        if random.random() < 0.5:
            payment_times[i] = '2024/13/01'
        else:
            payment_times[i] = 'invalid_date'
    
    # 生成商品类别
    categories_list = [random.choice(categories) for _ in range(num_orders)]
    
    # 添加缺失值
    for i in random.sample(range(num_orders), 80):
        if random.random() < 0.25:
            user_ids[i] = None
        elif random.random() < 0.5:
            payment_times[i] = None
        else:
            categories_list[i] = None
    
    # 创建DataFrame
    df = pd.DataFrame({
        '订单ID': order_ids,
        '用户ID': user_ids,
        '支付金额': payment_amounts,
        '支付时间': payment_times,
        '商品类别': categories_list
    })
    
    # 添加重复数据
    duplicates = df.sample(n=100, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # 保存数据
    df.to_csv(file_path, index=False, encoding='utf-8-sig')
    print("✓ 模拟数据集已生成: {} (共{}条记录)".format(file_path, len(df)))
    return df

# ==================== 步骤2：数据清洗 ====================
def load_and_clean_data(file_path='ecommerce_orders.csv'):
    """加载并清洗电商订单数据"""
    df = pd.read_csv(file_path, encoding='utf-8-sig')
    original_count = len(df)
    
    print("\n" + "="*60)
    print("📊 数据清洗报告")
    print("="*60)
    print("原始数据量: {} 条".format(original_count))
    
    # 1. 删除重复值
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        df = df.drop_duplicates()
        print("- 删除重复值: {} 条".format(duplicate_count))
    
    # 2. 删除缺失值
    df = df.dropna(subset=['订单ID', '用户ID', '支付时间', '商品类别'])
    df['支付金额'] = df['支付金额'].fillna(df['支付金额'].mean())
    
    # 3. 删除支付金额≤0的记录
    invalid_amount_count = len(df[df['支付金额'] <= 0])
    df = df[df['支付金额'] > 0]
    print("- 删除支付金额≤0的记录: {} 条".format(invalid_amount_count))
    
    # 4. 使用3σ原则处理极端值
    mean_amount = df['支付金额'].mean()
    std_amount = df['支付金额'].std()
    upper_bound = mean_amount + 3 * std_amount
    extreme_count = len(df[df['支付金额'] > upper_bound])
    df = df[df['支付金额'] <= upper_bound]
    print("- 删除极端异常值（3σ原则）: {} 条".format(extreme_count))
    
    # 5. 转换时间格式
    def parse_datetime(time_str):
        if pd.isna(time_str):
            return pd.NaT
        try:
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M', '%Y-%m-%d', '%Y/%m/%d']:
                try:
                    return pd.to_datetime(time_str, format=fmt)
                except:
                    continue
            return pd.to_datetime(time_str)
        except:
            return pd.NaT
    
    df['支付时间'] = df['支付时间'].apply(parse_datetime)
    invalid_time_count = df['支付时间'].isna().sum()
    df = df.dropna(subset=['支付时间'])
    print("- 删除无效时间格式记录: {} 条".format(invalid_time_count))
    
    # 6. 数据类型转换
    df['订单ID'] = df['订单ID'].astype(str)
    df['用户ID'] = df['用户ID'].astype(str)
    df['支付金额'] = df['支付金额'].astype(float)
    df['商品类别'] = df['商品类别'].astype(str)
    
    # 添加日期维度
    df['支付日期'] = df['支付时间'].dt.date
    df['支付月份'] = df['支付时间'].dt.to_period('M')
    df['支付星期'] = df['支付时间'].dt.day_name()
    
    print("-"*60)
    print("清洗后数据量: {} 条".format(len(df)))
    print("数据清洗率: {:.2f}%".format(len(df)/original_count*100))
    print("="*60)
    
    # 保存清洗后数据
    df.to_csv('cleaned_ecommerce_orders.csv', index=False, encoding='utf-8-sig')
    print("✓ 清洗后数据已保存: cleaned_ecommerce_orders.csv")
    
    return df

# ==================== 步骤3：统计分析 ====================
def analyze_time_dimension(df):
    """时间维度分析：每日成交额及环比增长率"""
    daily_sales = df.groupby('支付日期')['支付金额'].sum().reset_index()
    daily_sales.columns = ['日期', '当日成交额']
    
    # 计算环比增长率
    daily_sales['上一日成交额'] = daily_sales['当日成交额'].shift(1)
    daily_sales['环比增长率(%)'] = ((daily_sales['当日成交额'] - daily_sales['上一日成交额']) / daily_sales['上一日成交额'] * 100).round(2)
    daily_sales.loc[0, '环比增长率(%)'] = 0
    
    daily_sales['当日成交额'] = daily_sales['当日成交额'].round(2)
    daily_sales['上一日成交额'] = daily_sales['上一日成交额'].round(2)
    
    print("\n" + "="*60)
    print("📈 时间维度分析结果")
    print("="*60)
    print("统计周期: {} 至 {}".format(daily_sales['日期'].iloc[0], daily_sales['日期'].iloc[-1]))
    print("总成交额: {:,.2f} 元".format(daily_sales['当日成交额'].sum()))
    print("日均成交额: {:,.2f} 元".format(daily_sales['当日成交额'].mean()))
    print("最高日成交额: {:,.2f} 元".format(daily_sales['当日成交额'].max()))
    print("最低日成交额: {:,.2f} 元".format(daily_sales['当日成交额'].min()))
    print("="*60)
    
    daily_sales.to_csv('daily_sales_analysis.csv', index=False, encoding='utf-8-sig')
    return daily_sales

def analyze_category_dimension(df):
    """品类维度分析：各商品类别成交额及占比"""
    category_sales = df.groupby('商品类别')['支付金额'].agg(['sum', 'count']).reset_index()
    category_sales.columns = ['商品类别', '总成交额', '订单数量']
    
    total_sales = category_sales['总成交额'].sum()
    category_sales['成交额占比(%)'] = (category_sales['总成交额'] / total_sales * 100).round(2)
    category_sales = category_sales.sort_values('成交额占比(%)', ascending=False).reset_index(drop=True)
    category_sales['总成交额'] = category_sales['总成交额'].round(2)
    category_sales['平均客单价'] = (category_sales['总成交额'] / category_sales['订单数量']).round(2)
    
    print("\n" + "="*60)
    print("🏷️  品类维度分析结果")
    print("="*60)
    print("商品类别总数: {} 个".format(len(category_sales)))
    print("总成交额: {:,.2f} 元".format(total_sales))
    print("-"*60)
    print("销售Top3品类:")
    for _, row in category_sales.head(3).iterrows():
        print("  - {}: {}% (¥{:,.0f})".format(row['商品类别'], row['成交额占比(%)'], row['总成交额']))
    print("="*60)
    
    category_sales.to_csv('category_sales_analysis.csv', index=False, encoding='utf-8-sig')
    return category_sales

def analyze_user_dimension(df, high_spender_threshold=500):
    """用户维度分析：高消费用户统计"""
    user_spending = df.groupby('用户ID')['支付金额'].agg(['sum', 'count']).reset_index()
    user_spending.columns = ['用户ID', '累计消费金额', '订单数量']
    
    high_spenders = user_spending[user_spending['累计消费金额'] >= high_spender_threshold]
    total_users = len(user_spending)
    high_spender_count = len(high_spenders)
    high_spender_ratio = high_spender_count / total_users * 100
    
    high_spender_total = high_spenders['累计消费金额'].sum()
    all_user_total = user_spending['累计消费金额'].sum()
    high_spender_amount_ratio = high_spender_total / all_user_total * 100
    
    user_stats = {
        '总用户数': total_users,
        '高消费用户数': high_spender_count,
        '高消费用户占比(%)': round(high_spender_ratio, 2),
        '高消费用户累计消费': round(high_spender_total, 2),
        '高消费用户成交额占比(%)': round(high_spender_amount_ratio, 2),
        '用户人均消费': round(all_user_total/total_users, 2),
        '高消费用户人均消费': round(high_spender_total/high_spender_count if high_spender_count > 0 else 0, 2)
    }
    
    print("\n" + "="*60)
    print("👥 用户维度分析结果")
    print("="*60)
    print("总用户数: {} 人".format(total_users))
    print("高消费用户(≥{}元): {} 人 ({:.2f}%)".format(high_spender_threshold, high_spender_count, high_spender_ratio))
    print("高消费用户贡献成交额: {:.2f}%".format(high_spender_amount_ratio))
    print("用户人均消费: {:,.2f} 元".format(user_stats['用户人均消费']))
    print("高消费用户人均消费: {:,.2f} 元".format(user_stats['高消费用户人均消费']))
    print("="*60)
    
    return user_stats

# ==================== 步骤4：可视化 ====================
def plot_daily_sales(daily_sales):
    """绘制每日成交额：折线图+柱状图"""
    setup_chinese_font()
    daily_sales['日期'] = pd.to_datetime(daily_sales['日期'])
    tick_interval = max(1, len(daily_sales) // 15)
    
    fig, ax1 = plt.subplots(figsize=(14, 8))
    
    # 柱状图
    ax1.bar(daily_sales['日期'], daily_sales['当日成交额'], 
            color=COLORS['primary'], alpha=0.6, label='当日成交额')
    ax1.set_xlabel('日期')
    ax1.set_ylabel('成交额（元）', color=COLORS['primary'])
    ax1.tick_params(axis='y', labelcolor=COLORS['primary'])
    
    # 折线图
    ax2 = ax1.twinx()
    ax2.plot(daily_sales['日期'], daily_sales['当日成交额'], 
             color=COLORS['danger'], linewidth=2, marker='o', markersize=4, label='成交额趋势')
    ax2.set_ylabel('成交额趋势（元）', color=COLORS['danger'])
    ax2.tick_params(axis='y', labelcolor=COLORS['danger'])
    
    # 标题和图例
    plt.title('每日成交额趋势分析（柱状图+折线图）', fontsize=16, pad=20)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    # x轴格式
    ax1.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d'))
    ax1.xaxis.set_major_locator(plt.matplotlib.dates.DayLocator(interval=tick_interval))
    plt.xticks(rotation=45, ha='right')
    
    # 标注极值
    max_idx = daily_sales['当日成交额'].idxmax()
    min_idx = daily_sales['当日成交额'].idxmin()
    max_val = daily_sales['当日成交额'].iloc[max_idx]
    min_val = daily_sales['当日成交额'].iloc[min_idx]
    
    ax1.annotate('最高: {:.0f}元'.format(max_val),
                  xy=(daily_sales['日期'].iloc[max_idx], max_val),
                  xytext=(10, 10), textcoords='offset points',
                  bbox=dict(boxstyle='round,pad=0.3', fc='yellow', alpha=0.5),
                  arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    ax1.annotate('最低: {:.0f}元'.format(min_val),
                  xy=(daily_sales['日期'].iloc[min_idx], min_val),
                  xytext=(10, -30), textcoords='offset points',
                  bbox=dict(boxstyle='round,pad=0.3', fc='lightblue', alpha=0.5),
                  arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    plt.tight_layout()
    plt.savefig('daily_sales_chart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 每日成交额图表已保存: daily_sales_chart.png")

def plot_daily_growth_rate(daily_sales):
    """绘制环比增长率折线图"""
    setup_chinese_font()
    daily_sales['日期'] = pd.to_datetime(daily_sales['日期'])
    tick_interval = max(1, len(daily_sales) // 15)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    growth_data = daily_sales.iloc[1:].copy()
    
    ax.plot(growth_data['日期'], growth_data['环比增长率(%)'], 
            color=COLORS['secondary'], linewidth=2, marker='o', markersize=5, label='环比增长率')
    
    ax.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='零增长线')
    ax.fill_between(growth_data['日期'], growth_data['环比增长率(%)'], 0, 
                    where=(growth_data['环比增长率(%)'] > 0),
                    color='green', alpha=0.3, interpolate=True, label='正增长区域')
    ax.fill_between(growth_data['日期'], growth_data['环比增长率(%)'], 0, 
                    where=(growth_data['环比增长率(%)'] < 0),
                    color='red', alpha=0.3, interpolate=True, label='负增长区域')
    
    ax.set_xlabel('日期')
    ax.set_ylabel('环比增长率（%）')
    ax.set_title('每日成交额环比增长率趋势', fontsize=16, pad=20)
    ax.legend()
    
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d'))
    ax.xaxis.set_major_locator(plt.matplotlib.dates.DayLocator(interval=tick_interval))
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig('daily_growth_rate.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 环比增长率图表已保存: daily_growth_rate.png")

def plot_category_sales(category_sales):
    """绘制商品类别饼图"""
    setup_chinese_font()
    fig, ax = plt.subplots(figsize=(10, 10))
    
    labels = category_sales['商品类别'].tolist()
    sizes = category_sales['成交额占比(%)'].tolist()
    colors = CATEGORY_COLORS[:len(labels)]
    explode = [0.1 if i == 0 else 0 for i in range(len(labels))]
    
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct='%1.1f%%', pctdistance=0.85,
                                       shadow=False, startangle=90,
                                       textprops={'fontsize': 10, 'weight': 'bold'})
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(9)
    
    ax.axis('equal')
    ax.set_title('商品类别成交额占比分布', fontsize=16, pad=20)
    ax.legend(wedges, labels, title="商品类别", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
    
    plt.tight_layout()
    plt.savefig('category_sales_pie.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 商品类别饼图已保存: category_sales_pie.png")

def plot_high_spender_ratio(user_stats):
    """绘制高消费用户占比分析图"""
    setup_chinese_font()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # 环形饼图 - 用户数量占比
    ax1.pie(
        [user_stats['高消费用户数'], user_stats['总用户数'] - user_stats['高消费用户数']],
        labels=['高消费用户', '普通用户'],
        colors=[COLORS['success'], COLORS['light']],
        autopct='%1.1f%%',
        pctdistance=0.85,
        wedgeprops=dict(width=0.3, edgecolor='w'),
        startangle=90,
        textprops={'fontsize': 12, 'weight': 'bold'})
    
    ax1.axis('equal')
    ax1.set_title('高消费用户占比（人数）', fontsize=14, pad=20)
    ax1.text(0, 0, '总用户数\n{}人'.format(user_stats['总用户数']), 
             ha='center', va='center', fontsize=12)
    
    # 柱状图 - 成交额贡献对比
    categories = ['高消费用户', '普通用户']
    amount_ratios = [user_stats['高消费用户成交额占比(%)'], 100 - user_stats['高消费用户成交额占比(%)']]
    
    bars = ax2.bar(categories, amount_ratios, color=[COLORS['success'], COLORS['warning']])
    ax2.set_ylabel('成交额贡献占比（%）')
    ax2.set_title('高消费用户 vs 普通用户 成交额贡献对比', fontsize=14, pad=20)
    ax2.set_ylim(0, 100)
    
    for bar, ratio in zip(bars, amount_ratios):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                 '{:.1f}%'.format(ratio),
                 ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('high_spender_chart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 高消费用户分析图表已保存: high_spender_chart.png")

# ==================== 步骤5：业务解读 ====================
def generate_business_insights(daily_sales, category_sales, user_stats):
    """生成业务解读报告"""
    total_amount = daily_sales['当日成交额'].sum().round(2)
    avg_daily = daily_sales['当日成交额'].mean().round(2)
    max_day = daily_sales.loc[daily_sales['当日成交额'].idxmax()]
    min_day = daily_sales.loc[daily_sales['当日成交额'].idxmin()]
    top3_categories = category_sales.head(3)
    top3_ratio = top3_categories['成交额占比(%)'].sum().round(2)
    weak_category = category_sales.iloc[-1]['商品类别']
    
    insights = """
================================================================
📊 电商订单数据分析 - 业务意义解读报告
================================================================

生成时间: {generate_time}

【一、数据集基本情况】
----------------------------------------------------------------
• 统计周期: {start_date} 至 {end_date}
• 有效订单数: {order_count} 单
• 总成交额: {total_amount:,.2f} 元
• 日均成交额: {avg_daily:,.2f} 元

【二、时间维度分析 - 经营趋势洞察】
----------------------------------------------------------------
1. 经营状况评估：
   • 周期内平台经营稳定，日均成交额保持在 {avg_daily:,.0f} 元水平
   • 最高日成交额出现在 {max_date}，达到 {max_amount:,.2f} 元
   • 最低日成交额出现在 {min_date}，仅 {min_amount:,.2f} 元

2. 业务价值：
   • 每日成交额趋势可直观反映平台整体经营状况和市场热度
   • 峰值日期可用于评估营销活动效果，分析用户消费行为规律
   • 低谷日期可用于分析季节性因素影响，或作为运营策略调整参考
   • 环比增长率波动幅度反映市场需求稳定性和用户消费敏感度

【三、品类维度分析 - 商品结构洞察】
----------------------------------------------------------------
1. 核心品类识别：
   • {top1}、{top2}、{top3} 为销售额前三品类
   • 前三品类合计贡献 {top3_ratio}% 的成交额，头部效应显著
   • 各品类客单价在 {price_min:.0f}-{price_max:.0f} 元之间，差异不大

2. 业务价值：
   • 品类销售占比数据直接指导库存规划和采购决策，核心品类需重点保障
   • 客单价数据可用于制定针对性的品类营销策略和定价策略
   • 弱势品类（{weak_category}等）可考虑优化商品结构或淘汰
   • 为品类组合营销（如捆绑销售）提供数据支撑

【四、用户维度分析 - 用户质量洞察】
----------------------------------------------------------------
1. 用户质量评估：
   • 高消费用户（累计消费≥500元）占比达 {high_ratio}%
   • 仅 {high_ratio}% 的高消费用户贡献了 {high_amount_ratio}% 的成交额
   • 用户人均消费 {avg_spend:,.2f} 元，高消费用户人均消费更高达 {high_avg_spend:,.2f} 元

2. 业务价值：
   • 高消费用户是平台的核心价值用户，需重点维护其忠诚度
   • 可针对高消费用户推出专属服务、会员体系或精准营销活动
   • 用户消费区间分布反映了平台用户质量结构优良
   • 少量普通用户（{normal_ratio:.1f}%）仍有较大提升空间，可通过运营手段转化

【五、总结建议】
----------------------------------------------------------------
1. 运营建议：
   • 重点关注核心品类的供应链稳定性，保障库存充足
   • 针对高消费用户群体，设计专属营销方案提升复购率
   • 分析成交额波动规律，合理规划营销活动时机

2. 商品建议：
   • 强化头部品类优势，考虑拓展相关品类或增加SKU
   • 优化弱势品类结构，或进行品类重新定位
   • 根据客单价数据，制定差异化定价策略

3. 用户建议：
   • 建立高消费用户分层运营体系，提供差异化服务
   • 针对普通用户，通过优惠活动等方式促进消费升级
   • 持续关注用户消费行为变化，及时调整运营策略

================================================================
报告结束
================================================================
""".format(
        generate_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        start_date=daily_sales['日期'].iloc[0],
        end_date=daily_sales['日期'].iloc[-1],
        order_count=len(pd.read_csv('cleaned_ecommerce_orders.csv')),
        total_amount=total_amount,
        avg_daily=avg_daily,
        max_date=max_day['日期'],
        max_amount=max_day['当日成交额'],
        min_date=min_day['日期'],
        min_amount=min_day['当日成交额'],
        top1=top3_categories.iloc[0]['商品类别'],
        top2=top3_categories.iloc[1]['商品类别'],
        top3=top3_categories.iloc[2]['商品类别'],
        top3_ratio=top3_ratio,
        price_min=category_sales['平均客单价'].min(),
        price_max=category_sales['平均客单价'].max(),
        weak_category=weak_category,
        high_ratio=user_stats['高消费用户占比(%)'],
        high_amount_ratio=user_stats['高消费用户成交额占比(%)'],
        avg_spend=user_stats['用户人均消费'],
        high_avg_spend=user_stats['高消费用户人均消费'],
        normal_ratio=100-user_stats['高消费用户占比(%)']
    )
    
    with open('business_insights_report.txt', 'w', encoding='utf-8') as f:
        f.write(insights)
    
    print("\n✓ 业务解读报告已保存: business_insights_report.txt")
    return insights

# ==================== 主函数 ====================
def main():
    """主执行函数"""
    print("\n" + "="*70)
    print("🚀 电商订单数据分析全流程开始执行")
    print("="*70)
    
    try:
        # 步骤1：生成模拟数据
        print("\n【1/6】生成模拟数据集...")
        generate_sample_data()
        
        # 步骤2：数据清洗
        print("\n【2/6】数据清洗...")
        cleaned_df = load_and_clean_data()
        
        # 步骤3：统计分析
        print("\n【3/6】时间维度分析...")
        daily_sales = analyze_time_dimension(cleaned_df)
        
        print("\n【4/6】品类维度分析...")
        category_sales = analyze_category_dimension(cleaned_df)
        
        print("\n【5/6】用户维度分析...")
        user_stats = analyze_user_dimension(cleaned_df)
        
        # 步骤4：可视化
        print("\n【6/6】生成可视化图表...")
        plot_daily_sales(daily_sales)
        plot_daily_growth_rate(daily_sales)
        plot_category_sales(category_sales)
        plot_high_spender_ratio(user_stats)
        
        # 生成业务解读
        print("\n📝 生成业务解读报告...")
        generate_business_insights(daily_sales, category_sales, user_stats)
        
        print("\n" + "="*70)
        print("✅ 所有分析任务已完成！")
        print("="*70)
        print("\n📁 生成的文件清单：")
        print("  - ecommerce_orders.csv: 原始模拟数据")
        print("  - cleaned_ecommerce_orders.csv: 清洗后数据")
        print("  - daily_sales_analysis.csv: 每日成交额分析")
        print("  - category_sales_analysis.csv: 品类销售分析")
        print("  - daily_sales_chart.png: 每日成交额趋势图")
        print("  - daily_growth_rate.png: 环比增长率趋势图")
        print("  - category_sales_pie.png: 商品类别占比饼图")
        print("  - high_spender_chart.png: 高消费用户分析图")
        print("  - business_insights_report.txt: 业务解读报告")
        print("\n" + "="*70)
        
    except Exception as e:
        print("\n❌ 执行过程中出现错误: {}".format(str(e)))
        raise

if __name__ == "__main__":
    main()