"""
电商订单数据全流程分析
功能：数据清洗、统计计算、可视化展示
技术栈：Python + Pandas + Matplotlib
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import random
import warnings
import os
warnings.filterwarnings('ignore')

# ============================================
# 中文字体设置 - 使用系统字体文件
# ============================================
import matplotlib.font_manager as fm

# 尝试查找系统中的中文字体文件
def get_chinese_font():
    """获取可用的中文字体路径"""
    # 常见Windows中文字体路径
    possible_fonts = [
        'C:/Windows/Fonts/msyh.ttc',  # Microsoft YaHei
        'C:/Windows/Fonts/simhei.ttf',  # SimHei
        'C:/Windows/Fonts/simsun.ttc',  # SimSun
        'C:/Windows/Fonts/kaiti.ttf',   # KaiTi
        'C:/Windows/Fonts/fangsong.ttf', # FangSong
    ]
    
    for font_path in possible_fonts:
        if os.path.exists(font_path):
            return font_path
    
    # 如果找不到，返回None
    return None

# 设置中文字体
font_path = get_chinese_font()
if font_path:
    chinese_font = fm.FontProperties(fname=font_path)
    print(f"使用中文字体: {font_path}")
else:
    chinese_font = None
    print("警告: 未找到中文字体文件")

# 备用：同时设置rcParams
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'KaiTi', 'FangSong']
plt.rcParams['axes.unicode_minus'] = False

# ============================================
# 第一部分：生成模拟电商订单数据集（含脏数据）
# ============================================

def generate_ecommerce_data(output_file='ecommerce_orders.csv', n_records=1000):
    """
    生成模拟电商订单数据集，包含一定比例的脏数据用于清洗演示
    """
    print("=" * 60)
    print("第一步：生成模拟电商订单数据集")
    print("=" * 60)
    
    random.seed(42)
    np.random.seed(42)
    
    # 商品类别
    categories = ['电子产品', '服装鞋帽', '食品饮料', '家居用品', '美妆护肤', '运动户外', '图书文具']
    
    # 生成基础数据
    data = []
    base_date = datetime(2024, 1, 1)
    
    for i in range(n_records):
        # 订单ID
        order_id = f"ORD{str(i+1).zfill(6)}"
        
        # 用户ID（模拟部分用户多次购买）
        user_id = f"USER{str(random.randint(1, 200)).zfill(5)}"
        
        # 支付金额（正常范围 10-2000元）
        amount = round(random.uniform(10, 2000), 2)
        
        # 支付时间（2024年1月1日到3月31日）
        days_offset = random.randint(0, 90)
        hours = random.randint(0, 23)
        minutes = random.randint(0, 59)
        pay_time = base_date + timedelta(days=days_offset, hours=hours, minutes=minutes)
        
        # 商品类别
        category = random.choice(categories)
        
        data.append({
            '订单ID': order_id,
            '用户ID': user_id,
            '支付金额': amount,
            '支付时间': pay_time,
            '商品类别': category
        })
    
    # 插入脏数据（约10%的脏数据比例）
    dirty_data_count = int(n_records * 0.1)
    
    for i in range(dirty_data_count):
        idx = random.randint(0, n_records - 1)
        dirty_type = random.choice(['missing_amount', 'missing_time', 'missing_category', 
                                    'zero_amount', 'negative_amount', 'duplicate', 'wrong_time_format'])
        
        if dirty_type == 'missing_amount':
            data[idx]['支付金额'] = np.nan
        elif dirty_type == 'missing_time':
            data[idx]['支付时间'] = np.nan
        elif dirty_type == 'missing_category':
            data[idx]['商品类别'] = np.nan
        elif dirty_type == 'zero_amount':
            data[idx]['支付金额'] = 0
        elif dirty_type == 'negative_amount':
            data[idx]['支付金额'] = round(random.uniform(-500, -10), 2)
        elif dirty_type == 'duplicate':
            # 复制一条记录作为重复数据
            dup_idx = random.randint(0, n_records - 1)
            data.append(data[dup_idx].copy())
        elif dirty_type == 'wrong_time_format':
            data[idx]['支付时间'] = 'invalid_date'
    
    # 创建DataFrame并保存
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"✓ 已生成 {len(df)} 条订单数据（含脏数据）")
    print(f"✓ 数据文件已保存至: {output_file}")
    print(f"\n原始数据预览：")
    print(df.head(10))
    print(f"\n数据基本信息：")
    print(df.info())
    
    return df


# ============================================
# 第二部分：数据清洗模块
# ============================================

def clean_data(input_file='ecommerce_orders.csv'):
    """
    数据清洗：处理缺失值、重复值、异常值、错误时间格式
    """
    print("\n" + "=" * 60)
    print("第二步：数据清洗")
    print("=" * 60)
    
    # 加载数据
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    original_count = len(df)
    print(f"原始数据量: {original_count} 条")
    
    # 1. 处理重复值
    duplicate_count = df.duplicated().sum()
    df = df.drop_duplicates()
    print(f"✓ 删除重复值: {duplicate_count} 条")
    
    # 2. 处理缺失值
    missing_before = df.isnull().sum()
    print(f"\n缺失值统计（清洗前）：")
    print(missing_before[missing_before > 0])
    
    # 删除关键字段缺失的记录
    df = df.dropna(subset=['订单ID', '用户ID'])
    # 删除支付金额缺失的记录
    df = df.dropna(subset=['支付金额'])
    # 删除支付时间缺失的记录
    df = df.dropna(subset=['支付时间'])
    # 商品类别缺失的填充为"未知类别"
    df['商品类别'] = df['商品类别'].fillna('未知类别')
    
    missing_after = df.isnull().sum()
    print(f"\n缺失值统计（清洗后）：")
    print(missing_after[missing_after > 0] if missing_after.sum() > 0 else "无缺失值")
    
    # 3. 处理异常支付金额（<=0）
    invalid_amount = df[df['支付金额'] <= 0]
    print(f"\n✓ 异常支付金额（<=0）: {len(invalid_amount)} 条")
    if len(invalid_amount) > 0:
        print(f"  异常值示例: {invalid_amount['支付金额'].tolist()[:5]}")
    df = df[df['支付金额'] > 0]
    
    # 4. 处理错误时间格式
    def parse_time(time_val):
        """解析时间字符串"""
        if pd.isna(time_val):
            return None
        if isinstance(time_val, pd.Timestamp):
            return time_val
        try:
            return pd.to_datetime(time_val)
        except:
            return None
    
    df['支付时间'] = df['支付时间'].apply(parse_time)
    invalid_time = df['支付时间'].isnull().sum()
    print(f"✓ 错误时间格式: {invalid_time} 条")
    df = df.dropna(subset=['支付时间'])
    
    # 5. 提取日期字段（用于后续分析）
    df['日期'] = df['支付时间'].dt.date
    df['日期'] = pd.to_datetime(df['日期'])
    
    # 清洗结果统计
    cleaned_count = len(df)
    removed_count = original_count - cleaned_count
    
    print(f"\n清洗结果汇总：")
    print(f"  原始数据: {original_count} 条")
    print(f"  清洗后数据: {cleaned_count} 条")
    print(f"  删除数据: {removed_count} 条 ({removed_count/original_count*100:.2f}%)")
    
    print(f"\n清洗后数据预览：")
    print(df.head(10))
    
    # 保存清洗后的数据
    cleaned_file = 'ecommerce_orders_cleaned.csv'
    df.to_csv(cleaned_file, index=False, encoding='utf-8-sig')
    print(f"\n✓ 清洗后的数据已保存至: {cleaned_file}")
    
    return df


# ============================================
# 第三部分：核心统计指标计算
# ============================================

def calculate_metrics(df):
    """
    计算核心统计指标
    """
    print("\n" + "=" * 60)
    print("第三步：核心统计指标计算")
    print("=" * 60)
    
    metrics = {}
    
    # -------------------
    # 1. 时间维度分析
    # -------------------
    print("\n【时间维度分析】")
    
    # 每日成交额
    daily_amount = df.groupby('日期')['支付金额'].sum().reset_index()
    daily_amount.columns = ['日期', '成交额']
    daily_amount = daily_amount.sort_values('日期')
    
    # 计算环比增长率
    daily_amount['环比增长率'] = daily_amount['成交额'].pct_change() * 100
    daily_amount['环比增长率'] = daily_amount['环比增长率'].round(2)
    
    metrics['daily_amount'] = daily_amount
    
    print(f"✓ 统计周期: {daily_amount['日期'].min().date()} 至 {daily_amount['日期'].max().date()}")
    print(f"✓ 统计天数: {len(daily_amount)} 天")
    print(f"\n每日成交额及环比增长率（前10天）：")
    print(daily_amount.head(10).to_string(index=False))
    
    # 汇总统计
    total_amount = df['支付金额'].sum()
    avg_daily_amount = daily_amount['成交额'].mean()
    max_daily_amount = daily_amount['成交额'].max()
    min_daily_amount = daily_amount['成交额'].min()
    
    print(f"\n时间维度汇总：")
    print(f"  总成交额: ¥{total_amount:,.2f}")
    print(f"  日均成交额: ¥{avg_daily_amount:,.2f}")
    print(f"  最高日成交额: ¥{max_daily_amount:,.2f}")
    print(f"  最低日成交额: ¥{min_daily_amount:,.2f}")
    
    # -------------------
    # 2. 品类维度分析
    # -------------------
    print("\n【品类维度分析】")
    
    # 各品类成交额
    category_amount = df.groupby('商品类别')['支付金额'].sum().reset_index()
    category_amount.columns = ['商品类别', '成交额']
    category_amount['占比'] = (category_amount['成交额'] / total_amount * 100).round(2)
    category_amount = category_amount.sort_values('占比', ascending=False)
    
    metrics['category_amount'] = category_amount
    
    print(f"各商品类别成交额及占比（按占比降序）：")
    print(category_amount.to_string(index=False))
    
    # -------------------
    # 3. 用户维度分析
    # -------------------
    print("\n【用户维度分析】")
    
    # 统计每个用户的累计消费金额
    user_amount = df.groupby('用户ID')['支付金额'].sum().reset_index()
    user_amount.columns = ['用户ID', '累计消费金额']
    
    # 高消费用户定义：累计消费 >= 500元
    high_value_threshold = 500
    high_value_users = user_amount[user_amount['累计消费金额'] >= high_value_threshold]
    normal_users = user_amount[user_amount['累计消费金额'] < high_value_threshold]
    
    total_users = len(user_amount)
    high_value_user_count = len(high_value_users)
    normal_user_count = len(normal_users)
    high_value_ratio = (high_value_user_count / total_users * 100) if total_users > 0 else 0
    
    # 高消费用户贡献的成交额
    high_value_amount = high_value_users['累计消费金额'].sum()
    high_value_amount_ratio = (high_value_amount / total_amount * 100) if total_amount > 0 else 0
    
    metrics['user_analysis'] = {
        'total_users': total_users,
        'high_value_users': high_value_user_count,
        'normal_users': normal_user_count,
        'high_value_ratio': round(high_value_ratio, 2),
        'high_value_amount': high_value_amount,
        'high_value_amount_ratio': round(high_value_amount_ratio, 2),
        'user_amount': user_amount
    }
    
    print(f"高消费用户统计（累计消费 ≥ ¥{high_value_threshold}）：")
    print(f"  总用户数量: {total_users} 人")
    print(f"  高消费用户数量: {high_value_user_count} 人")
    print(f"  普通用户数量: {normal_user_count} 人")
    print(f"  高消费用户占比: {high_value_ratio:.2f}%")
    print(f"\n高消费用户价值分析：")
    print(f"  高消费用户贡献成交额: ¥{high_value_amount:,.2f}")
    print(f"  高消费用户成交额占比: {high_value_amount_ratio:.2f}%")
    print(f"  高消费用户人均消费: ¥{high_value_users['累计消费金额'].mean():,.2f}" if high_value_user_count > 0 else "  N/A")
    print(f"  普通用户人均消费: ¥{normal_users['累计消费金额'].mean():,.2f}" if normal_user_count > 0 else "  N/A")
    
    return metrics


# ============================================
# 第四部分：可视化展示
# ============================================

def create_visualizations(metrics):
    """
    创建可视化图表 - 使用fontproperties确保中文显示
    """
    print("\n" + "=" * 60)
    print("第四步：生成可视化图表")
    print("=" * 60)
    
    # 设置图表样式
    plt.style.use('seaborn-v0_8-whitegrid')
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8']
    
    # 获取中文字体
    chinese_font = globals().get('chinese_font', None)
    
    # -------------------
    # 图表1：每日成交额（折线图+柱状图组合）
    # -------------------
    print("\n生成图表1：每日成交额趋势图...")
    
    fig, ax1 = plt.subplots(figsize=(14, 6))
    
    daily_data = metrics['daily_amount']
    dates = daily_data['日期']
    amounts = daily_data['成交额']
    
    # 柱状图
    bars = ax1.bar(dates, amounts, color='#4ECDC4', alpha=0.6, label='每日成交额')
    if chinese_font:
        ax1.set_xlabel('日期', fontsize=12, fontproperties=chinese_font)
        ax1.set_ylabel('成交额（元）', fontsize=12, color='#4ECDC4', fontproperties=chinese_font)
    else:
        ax1.set_xlabel('日期', fontsize=12)
        ax1.set_ylabel('成交额（元）', fontsize=12, color='#4ECDC4')
    ax1.tick_params(axis='y', labelcolor='#4ECDC4')
    
    # 折线图
    ax2 = ax1.twinx()
    line = ax2.plot(dates, amounts, color='#FF6B6B', linewidth=2, marker='o', 
                    markersize=4, label='成交额趋势线')
    if chinese_font:
        ax2.set_ylabel('成交额（元）', fontsize=12, color='#FF6B6B', fontproperties=chinese_font)
    else:
        ax2.set_ylabel('成交额（元）', fontsize=12, color='#FF6B6B')
    ax2.tick_params(axis='y', labelcolor='#FF6B6B')
    
    # 设置标题和图例
    if chinese_font:
        plt.title('每日成交额趋势分析（折线+柱状图组合）', fontsize=14, fontweight='bold', pad=20, fontproperties=chinese_font)
    else:
        plt.title('每日成交额趋势分析（折线+柱状图组合）', fontsize=14, fontweight='bold', pad=20)
    
    # 合并图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    if chinese_font:
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', prop=chinese_font)
    else:
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    # 格式化x轴日期
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    plt.savefig('chart1_daily_amount.png', dpi=300, bbox_inches='tight')
    print("✓ 图表1已保存: chart1_daily_amount.png")
    plt.close()
    
    # -------------------
    # 图表2：每日环比增长率（折线图）
    # -------------------
    print("生成图表2：每日环比增长率...")
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    growth_rates = daily_data['环比增长率'].dropna()
    growth_dates = daily_data['日期'][1:]  # 第一天没有环比数据
    
    # 使用颜色区分正负增长
    colors_line = ['#4ECDC4' if x >= 0 else '#FF6B6B' for x in growth_rates]
    
    ax.plot(growth_dates, growth_rates, color='#45B7D1', linewidth=2, marker='o', 
            markersize=4, label='环比增长率')
    ax.axhline(y=0, color='gray', linestyle='--', linewidth=1, alpha=0.7)
    ax.fill_between(growth_dates, growth_rates, 0, 
                    where=[x >= 0 for x in growth_rates], 
                    color='#4ECDC4', alpha=0.3, label='正增长')
    ax.fill_between(growth_dates, growth_rates, 0, 
                    where=[x < 0 for x in growth_rates], 
                    color='#FF6B6B', alpha=0.3, label='负增长')
    
    if chinese_font:
        ax.set_xlabel('日期', fontsize=12, fontproperties=chinese_font)
        ax.set_ylabel('环比增长率（%）', fontsize=12, fontproperties=chinese_font)
        ax.set_title('每日成交额环比增长率趋势', fontsize=14, fontweight='bold', pad=20, fontproperties=chinese_font)
        ax.legend(loc='best', prop=chinese_font)
    else:
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('环比增长率（%）', fontsize=12)
        ax.set_title('每日成交额环比增长率趋势', fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    plt.savefig('chart2_growth_rate.png', dpi=300, bbox_inches='tight')
    print("✓ 图表2已保存: chart2_growth_rate.png")
    plt.close()
    
    # -------------------
    # 图表3：商品类别成交额占比（饼图）
    # -------------------
    print("生成图表3：商品类别成交额占比饼图...")
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    category_data = metrics['category_amount']
    categories = category_data['商品类别'].tolist()
    ratios = category_data['占比'].tolist()
    amounts = category_data['成交额'].tolist()
    
    # 创建饼图 - 使用textprops设置字体
    if chinese_font:
        wedges, texts, autotexts = ax.pie(ratios, labels=categories, autopct='%1.1f%%',
                                           colors=colors, startangle=90,
                                           textprops={'fontsize': 11, 'fontproperties': chinese_font})
    else:
        wedges, texts, autotexts = ax.pie(ratios, labels=categories, autopct='%1.1f%%',
                                           colors=colors, startangle=90,
                                           textprops={'fontsize': 11})
    
    # 设置标题
    if chinese_font:
        ax.set_title('各商品类别成交额占比分布', fontsize=14, fontweight='bold', pad=20, fontproperties=chinese_font)
    else:
        ax.set_title('各商品类别成交额占比分布', fontsize=14, fontweight='bold', pad=20)
    
    # 添加图例
    legend_labels = [f'{cat}: ¥{amt:,.0f} ({ratio}%)' 
                     for cat, amt, ratio in zip(categories, amounts, ratios)]
    if chinese_font:
        ax.legend(wedges, legend_labels, title="商品类别详情", loc="center left", 
                  bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9, prop=chinese_font)
    else:
        ax.legend(wedges, legend_labels, title="商品类别详情", loc="center left", 
                  bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)
    
    plt.tight_layout()
    
    plt.savefig('chart3_category_pie.png', dpi=300, bbox_inches='tight')
    print("✓ 图表3已保存: chart3_category_pie.png")
    plt.close()
    
    # -------------------
    # 图表4：高消费用户占比（环形饼图）
    # -------------------
    print("生成图表4：高消费用户占比环形图...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    user_data = metrics['user_analysis']
    
    # 左图：用户数量占比（环形图）
    user_labels = ['高消费用户', '普通用户']
    user_values = [user_data['high_value_users'], user_data['normal_users']]
    user_colors = ['#FF6B6B', '#4ECDC4']
    
    if chinese_font:
        wedges1, texts1, autotexts1 = ax1.pie(user_values, labels=user_labels, 
                                               autopct='%1.1f%%', colors=user_colors,
                                               startangle=90, wedgeprops=dict(width=0.5),
                                               textprops={'fontproperties': chinese_font})
        ax1.set_title(f'高消费用户数量占比\n（累计消费≥¥500）', fontsize=12, fontweight='bold', fontproperties=chinese_font)
    else:
        wedges1, texts1, autotexts1 = ax1.pie(user_values, labels=user_labels, 
                                               autopct='%1.1f%%', colors=user_colors,
                                               startangle=90, wedgeprops=dict(width=0.5))
        ax1.set_title(f'高消费用户数量占比\n（累计消费≥¥500）', fontsize=12, fontweight='bold')
    
    # 添加中心文字
    centre_circle = plt.Circle((0, 0), 0.3, fc='white')
    ax1.add_patch(centre_circle)
    if chinese_font:
        ax1.text(0, 0, f'总用户\n{user_data["total_users"]}人', ha='center', va='center', 
                 fontsize=11, fontweight='bold', fontproperties=chinese_font)
    else:
        ax1.text(0, 0, f'总用户\n{user_data["total_users"]}人', ha='center', va='center', 
                 fontsize=11, fontweight='bold')
    
    # 右图：成交额贡献占比（柱状图）
    amount_labels = ['高消费用户贡献', '普通用户贡献']
    amount_values = [user_data['high_value_amount'], 
                     user_data['user_amount']['累计消费金额'].sum() - user_data['high_value_amount']]
    
    bars = ax2.bar(amount_labels, amount_values, color=user_colors, alpha=0.8, edgecolor='white', linewidth=2)
    if chinese_font:
        ax2.set_ylabel('成交额（元）', fontsize=12, fontproperties=chinese_font)
        ax2.set_title('高消费用户 vs 普通用户成交额贡献', fontsize=12, fontweight='bold', fontproperties=chinese_font)
    else:
        ax2.set_ylabel('成交额（元）', fontsize=12)
        ax2.set_title('高消费用户 vs 普通用户成交额贡献', fontsize=12, fontweight='bold')
    
    # 添加数值标签
    for bar, val in zip(bars, amount_values):
        height = bar.get_height()
        if chinese_font:
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'¥{val:,.0f}\n({val/sum(amount_values)*100:.1f}%)',
                    ha='center', va='bottom', fontsize=10, fontproperties=chinese_font)
        else:
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'¥{val:,.0f}\n({val/sum(amount_values)*100:.1f}%)',
                    ha='center', va='bottom', fontsize=10)
    
    # 添加网格线
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    plt.savefig('chart4_user_analysis.png', dpi=300, bbox_inches='tight')
    print("✓ 图表4已保存: chart4_user_analysis.png")
    plt.close()
    
    print("\n✓ 所有图表生成完毕！")


# ============================================
# 第五部分：业务意义解读
# ============================================

def print_business_insights(metrics):
    """
    打印业务意义解读
    """
    print("\n" + "=" * 60)
    print("第五步：业务意义解读")
    print("=" * 60)
    
    daily_data = metrics['daily_amount']
    category_data = metrics['category_amount']
    user_data = metrics['user_analysis']
    
    print("""
┌─────────────────────────────────────────────────────────────┐
│                    业务洞察与建议                            │
└─────────────────────────────────────────────────────────────┘

【一、时间维度分析 - 每日成交额趋势】

📊 图表说明：
  • 图表1展示了统计周期内每日成交额的变化趋势
  • 图表2展示了每日环比增长率的波动情况

💡 业务价值：
  1. 经营健康度监测：成交额趋势直接反映电商平台的经营状况
     - 持续上升趋势：说明业务增长良好，营销策略有效
     - 波动较大：需关注是否存在促销周期性或外部因素影响
     - 下降趋势：需警惕市场竞争加剧或用户流失

  2. 环比增长率意义：
     - 正值增长：当日表现优于前一日，业务 momentum 良好
     - 负值增长：需分析原因（如工作日vs周末、促销活动结束等）
     - 波动幅度：过大波动可能预示业务不稳定

  3. 运营决策指导：
     - 识别销售高峰和低谷，优化库存和人员配置
     - 评估营销活动效果（活动前后对比）
     - 预测未来销售趋势，制定采购计划

📈 当前数据洞察：
  • 统计周期内总成交额：¥{:,.2f}
  • 日均成交额：¥{:,.2f}
  • 环比增长率均值：{:.2f}%

【二、品类维度分析 - 商品类别成交额占比】

📊 图表说明：
  • 图表3以饼图形式展示各商品类别的成交额占比
  • 按占比从高到低排序，直观呈现品类贡献度

💡 业务价值：
  1. 库存规划指导：
     - 高占比品类：需保证充足库存，避免断货
     - 低占比品类：控制库存水平，减少资金占用

  2. 营销策略制定：
     - 核心品类（占比高）：重点投入营销资源，巩固优势
     - 潜力品类（占比低但增长快）：加大推广力度，培育新增长点

  3. 供应链优化：
     - 根据品类销售占比，调整供应商合作策略
     - 优化采购频次和批量，降低采购成本

📈 当前数据洞察：""".format(
        daily_data['成交额'].sum(),
        daily_data['成交额'].mean(),
        daily_data['环比增长率'].mean()
    ))
    
    print("  • 品类排名（按成交额）：")
    for idx, row in category_data.iterrows():
        print(f"    {idx+1}. {row['商品类别']}: ¥{row['成交额']:,.2f} ({row['占比']}%)")
    
    print(f"""
【三、用户维度分析 - 高消费用户占比】

📊 图表说明：
  • 图表4左侧：高消费用户数量占比（环形图）
  • 图表4右侧：高消费用户与普通用户的成交额贡献对比（柱状图）

💡 业务价值：
  1. 用户质量评估：
     - 高消费用户占比体现平台的用户价值质量
     - 占比越高，说明平台吸引了更多高价值用户

  2. 帕累托法则（80/20法则）验证：
     - 通常20%的高价值用户贡献80%的成交额
     - 若高消费用户占比低但贡献高，符合健康生态
     - 若高消费用户占比高，需关注用户结构是否过于集中

  3. 精细化运营策略：
     - 高消费用户：提供VIP服务、专属优惠、个性化推荐
     - 普通用户：通过促销活动、满减优惠提升客单价
     - 用户分层运营，提升整体用户价值

  4. 用户生命周期管理：
     - 识别高消费用户特征，用于新用户获取定向
     - 建立高消费用户流失预警机制
     - 设计用户成长路径，促进普通用户向高消费用户转化

📈 当前数据洞察：
  • 高消费用户（≥¥500）占比：{user_data['high_value_ratio']}%
  • 高消费用户数量：{user_data['high_value_users']} 人
  • 高消费用户贡献成交额占比：{user_data['high_value_amount_ratio']}%
  • 用户价值集中度：{'较高' if user_data['high_value_amount_ratio'] > 60 else '适中' if user_data['high_value_amount_ratio'] > 40 else '较低'}

【四、综合建议】

🎯 短期行动建议：
  1. 针对TOP3品类优化库存，确保畅销品不缺货
  2. 分析高消费用户购买偏好，设计针对性营销活动
  3. 关注环比增长率波动较大的日期，分析影响因素

🎯 中长期战略规划：
  1. 建立用户分层运营体系，提升用户LTV（生命周期价值）
  2. 培育潜力品类，优化品类结构
  3. 建立数据监控仪表盘，实现实时经营监测

""")


# ============================================
# 主程序入口
# ============================================

def main():
    """
    主程序：执行全流程数据分析
    """
    print("\n" + "=" * 70)
    print(" " * 15 + "电商订单数据全流程分析系统")
    print("=" * 70)
    
    # 第一步：生成数据
    generate_ecommerce_data(n_records=1000)
    
    # 第二步：数据清洗
    df_cleaned = clean_data()
    
    # 第三步：计算核心指标
    metrics = calculate_metrics(df_cleaned)
    
    # 第四步：生成可视化图表
    create_visualizations(metrics)
    
    # 第五步：业务意义解读
    print_business_insights(metrics)
    
    print("\n" + "=" * 70)
    print(" " * 20 + "分析完成！")
    print("=" * 70)
    print("""
📁 输出文件清单：
  1. ecommerce_orders.csv - 原始数据集（含脏数据）
  2. ecommerce_orders_cleaned.csv - 清洗后的数据集
  3. chart1_daily_amount.png - 每日成交额趋势图
  4. chart2_growth_rate.png - 每日环比增长率图
  5. chart3_category_pie.png - 商品类别占比饼图
  6. chart4_user_analysis.png - 高消费用户分析图

✅ 所有分析任务已完成，请查看上述文件获取详细结果。
""")


if __name__ == "__main__":
    main()
