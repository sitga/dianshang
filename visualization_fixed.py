import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import font_manager
import numpy as np
from data_cleaning import load_and_clean_data
from statistics import analyze_time_dimension, analyze_category_dimension, analyze_user_dimension

# 配置Matplotlib支持中文显示
def setup_chinese_font():
    """配置Matplotlib中文显示"""
    # 设置中文字体
    font_path = 'C:/Windows/Fonts/simsun.ttc'  # Windows系统宋体字体路径
    try:
        font_manager.fontManager.addfont(font_path)
        plt.rcParams['font.sans-serif'] = ['SimSun', 'DejaVu Sans']
    except:
        # 备用方案
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial Unicode MS']
    
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    plt.rcParams['font.size'] = 10
    plt.rcParams['figure.dpi'] = 100

# 设置配色方案
COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'success': '#2ca02c',
    'danger': '#d62728',
    'warning': '#ffc107',
    'info': '#17a2b8',
    'light': '#f8f9fa',
    'dark': '#343a40'
}

# 商品类别配色
CATEGORY_COLORS = [
    '#e6194B', '#3cb44b', '#ffe119', '#4363d8', '#f58231', 
    '#911eb4', '#42d4f4', '#f032e6', '#bfef45', '#fabebe'
]

def plot_daily_sales(daily_sales, save_path='daily_sales_chart.png'):
    """
    绘制每日成交额：折线图 + 柱状图组合展示
    """
    setup_chinese_font()
    
    # 转换日期格式
    daily_sales['日期'] = pd.to_datetime(daily_sales['日期'])
    # 为了x轴显示更清晰，只显示部分日期标签
    tick_interval = max(1, len(daily_sales) // 15)
    
    fig, ax1 = plt.subplots(figsize=(14, 8))
    
    # 柱状图 - 成交额
    bars = ax1.bar(daily_sales['日期'], daily_sales['当日成交额'], 
                 color=COLORS['primary'], alpha=0.6, label='当日成交额')
    ax1.set_xlabel('日期')
    ax1.set_ylabel('成交额（元）', color=COLORS['primary'])
    ax1.tick_params(axis='y', labelcolor=COLORS['primary'])
    
    # 折线图 - 成交额趋势
    ax2 = ax1.twinx()
    line, = ax2.plot(daily_sales['日期'], daily_sales['当日成交额'], 
                     color=COLORS['danger'], linewidth=2, marker='o', 
                     markersize=4, label='成交额趋势')
    ax2.set_ylabel('成交额趋势（元）', color=COLORS['danger'])
    ax2.tick_params(axis='y', labelcolor=COLORS['danger'])
    
    # 设置标题和图例
    plt.title('每日成交额趋势分析（柱状图+折线图）', fontsize=16, pad=20)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    # 设置x轴日期显示
    ax1.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d'))
    ax1.xaxis.set_major_locator(plt.matplotlib.dates.DayLocator(interval=tick_interval))
    plt.xticks(rotation=45, ha='right')
    
    # 标注最高和最低值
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
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()
    print(f"每日成交额图表已保存: {save_path}")
    plt.close()

def plot_daily_growth_rate(daily_sales, save_path='daily_growth_rate.png'):
    """
    每日环比增长率：单独折线图展示
    """
    setup_chinese_font()
    
    daily_sales['日期'] = pd.to_datetime(daily_sales['日期'])
    tick_interval = max(1, len(daily_sales) // 15)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # 跳过第一天（无环比数据）
    growth_data = daily_sales.iloc[1:].copy()
    
    # 绘制环比增长率折线图
    line, = ax.plot(growth_data['日期'], growth_data['环比增长率(%)'], 
                    color=COLORS['secondary'], linewidth=2, marker='o', markersize=5, 
                    label='环比增长率')
    
    # 添加0基准线
    ax.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='零增长线')
    
    # 填充正负区域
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
    
    # 设置x轴日期显示
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d'))
    ax.xaxis.set_major_locator(plt.matplotlib.dates.DayLocator(interval=tick_interval))
    plt.xticks(rotation=45, ha='right')
    
    # 标注最大增长和最大下跌
    max_growth_idx = growth_data['环比增长率(%)'].idxmax()
    min_growth_idx = growth_data['环比增长率(%)'].idxmin()
    
    max_growth = growth_data['环比增长率(%)'].loc[max_growth_idx]
    min_growth = growth_data['环比增长率(%)'].loc[min_growth_idx]
    
    ax.annotate('最大涨幅: {:.2f}%'.format(max_growth),
                  xy=(growth_data['日期'].loc[max_growth_idx], max_growth),
                  xytext=(10, 10), textcoords='offset points',
                  bbox=dict(boxstyle='round,pad=0.3', fc='lightgreen', alpha=0.5),
                  arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    ax.annotate('最大跌幅: {:.2f}%'.format(min_growth),
                  xy=(growth_data['日期'].loc[min_growth_idx], min_growth),
                  xytext=(10, -30), textcoords='offset points',
                  bbox=dict(boxstyle='round,pad=0.3', fc='pink', alpha=0.5),
                  arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()
    print(f"每日环比增长率图表已保存: {save_path}")
    plt.close()

def plot_category_sales(category_sales, save_path='category_sales_pie.png'):
    """
    商品类别成交额占比：饼图展示
    """
    setup_chinese_font()
    
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # 准备数据
    labels = category_sales['商品类别'].tolist()
    sizes = category_sales['成交额占比(%)'].tolist()
    colors = CATEGORY_COLORS[:len(labels)]
    
    # 突出显示占比最高的类别
    explode = [0.1 if i == 0 else 0 for i in range(len(labels))]  # 突出最大的一块
    
    # 绘制饼图
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct='%1.1f%%', pctdistance=0.85,
                                       shadow=False, startangle=90,
                                       textprops={'fontsize': 10, 'weight': 'bold'})
    
    # 美化标签
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(9)
    
    # 确保饼图是圆形的
    ax.axis('equal')
    
    # 添加标题
    ax.set_title('商品类别成交额占比分布', fontsize=16, pad=20)
    
    # 添加图例
    ax.legend(wedges, labels,
              title="商品类别",
              loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1))
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()
    print(f"商品类别饼图已保存: {save_path}")
    plt.close()

def plot_high_spender_ratio(user_stats, save_path='high_spender_chart.png'):
    """
    高消费用户占比：环形饼图展示
    """
    setup_chinese_font()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # 环形饼图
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
    
    # 添加中心文本
    ax1.text(0, 0, '总用户数\n{}人'.format(user_stats['总用户数']), 
              ha='center', va='center', fontsize=12)
    
    # 第二个图：成交额贡献对比
    categories = ['高消费用户', '普通用户']
    amount_ratios = [user_stats['高消费用户成交额占比(%)'], 100 - user_stats['高消费用户成交额占比(%)']]
    
    bars = ax2.bar(categories, amount_ratios, color=[COLORS['success'], COLORS['warning']])
    ax2.set_ylabel('成交额贡献占比（%）')
    ax2.set_title('高消费用户 vs 普通用户 成交额贡献对比', fontsize=14, pad=20)
    ax2.set_ylim(0, 100)
    
    # 添加数值标签
    for bar, ratio in zip(bars, amount_ratios):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                '{:.1f}%'.format(ratio),
                ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()
    print(f"高消费用户分析图表已保存: {save_path}")
    plt.close()

def generate_business_insights(daily_sales, category_sales, user_stats):
    """
    生成业务意义解读
    """
    insights = []
    
    # 时间维度洞察
    total_amount = daily_sales['当日成交额'].sum().round(2)
    avg_daily = daily_sales['当日成交额'].mean().round(2)
    max_day = daily_sales.loc[daily_sales['当日成交额'].idxmax()]
    min_day = daily_sales.loc[daily_sales['当日成交额'].idxmin()]
    
    insights.append("="*60)
    insights.append("📊 业务意义解读")
    insights.append("="*60)
    
    insights.append("\n【一、时间维度分析 - 经营趋势洞察】")
    insights.append("-"*60)
    insights.append("1. 整体经营情况：统计周期内总成交额为 {:,.2f} 元，日均成交额 {:,.2f} 元".format(total_amount, avg_daily))
    insights.append("2. 峰值分析：最高日成交额出现在 {}，达到 {:,.2f} 元".format(max_day['日期'], max_day['当日成交额']))
    insights.append("3. 低谷分析：最低日成交额出现在 {}，仅 {:,.2f} 元".format(min_day['日期'], min_day['当日成交额']))
    insights.append("4. 业务价值：")
    insights.append("   - 通过每日成交额趋势可直观反映平台整体经营状况")
    insights.append("   - 峰值日期是进行营销活动效果评估的重要依据")
    insights.append("   - 低谷日期可用于分析季节性因素或运营策略调整效果")
    insights.append("   - 环比增长率波动反映市场需求稳定性和市场敏感度")
    
    # 品类维度洞察
    top3_categories = category_sales.head(3)
    top3_ratio = top3_categories['成交额占比(%)'].sum().round(2)
    
    insights.append("\n【二、品类维度分析 - 商品结构洞察】")
    insights.append("-"*60)
    insights.append("1. 核心品类：{} 为销售额前三品类，合计贡献 {}% 的成交额".format('、'.join(top3_categories['商品类别'].tolist()), top3_ratio))
    insights.append("2. 品类集中度：头部效应明显，需重点关注核心品类的库存和供应链管理")
    
    for _, row in top3_categories.iterrows():
        insights.append("   - {}: {}% 成交额，客单价 {} 元".format(row['商品类别'], row['成交额占比(%)'], row['平均客单价']))
    insights.append("3. 业务价值：")
    insights.append("   - 品类销售占比指导库存规划和采购决策")
    insights.append("   - 客单价数据可用于品类营销策略制定")
    insights.append("   - 弱势品类可考虑优化或淘汰")
    insights.append("   - 为品类组合策略提供数据支撑")
    
    # 用户维度洞察
    insights.append("\n【三、用户维度分析 - 用户质量洞察】")
    insights.append("-"*60)
    insights.append("1. 用户质量：高消费用户（累计消费≥500元）占比 {}%".format(user_stats['高消费用户占比(%)']))
    insights.append("2. 贡献度：高消费用户贡献了 {}% 的成交额".format(user_stats['高消费用户成交额占比(%)']))
    insights.append("3. 消费能力：")
    insights.append("   - 用户人均消费 {} 元".format(user_stats['用户人均消费']))
    insights.append("   - 高消费用户人均消费 {} 元".format(user_stats['高消费用户人均消费']))
    insights.append("4. 业务价值：")
    insights.append("   - 高消费用户是平台核心价值用户，需重点维护")
    insights.append("   - 可针对高消费用户推出专属服务和精准营销")
    insights.append("   - 用户消费区间分布反映用户质量结构")
    insights.append("   - 普通用户有提升空间，可通过运营手段转化提升")
    
    insights.append("\n" + "="*60)
    return "\n".join(insights)

if __name__ == "__main__":
    # 加载数据并分析
    cleaned_df, _ = load_and_clean_data()
    daily_sales = analyze_time_dimension(cleaned_df)
    category_sales = analyze_category_dimension(cleaned_df)
    user_stats = analyze_user_dimension(cleaned_df)
    
    # 生成可视化图表
    print("\n" + "="*60)
    print("开始生成可视化图表...")
    print("="*60)
    
    plot_daily_sales(daily_sales)
    plot_daily_growth_rate(daily_sales)
    plot_category_sales(category_sales)
    plot_high_spender_ratio(user_stats)
    
    # 生成业务解读
    insights = generate_business_insights(daily_sales, category_sales, user_stats)
    print(insights)
    
    # 保存业务解读
    with open('business_insights.txt', 'w', encoding='utf-8') as f:
        f.write(insights)
    print("\n业务解读报告已保存: business_insights.txt")
    
    print("\n" + "="*60)
    print("所有分析完成！")
    print("="*60)