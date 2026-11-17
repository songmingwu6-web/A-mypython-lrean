import csv
from datetime import datetime
from matplotlib import pyplot as plt
from matplotlib.dates import DateFormatter, DayLocator

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def read_rainfall_data(filename, year=None, month=None):
    """读取降雨量数据"""
    dates = []
    rainfall = []
    
    with open(filename) as f:
        reader = csv.reader(f)
        header_row = next(reader)
        
        print("CSV文件的列名:")
        for index, column_header in enumerate(header_row):
            print(f"{index}: {column_header}")
        
        # PRCP在第7列(索引6)
        for row in reader:
            try:
                current_date = datetime.strptime(row[1], '%Y-%m-%d')
                
                # 年份和月份过滤
                if year and current_date.year != year:
                    continue
                if month and current_date.month != month:
                    continue
                
                # 获取降雨量数据(索引6)，转换为毫米
                prcp = float(row[6].strip()) / 10
                
                dates.append(current_date)
                rainfall.append(prcp)
            except ValueError:
                print(f"数据格式错误: {row}")
    
    return dates, rainfall

# 读取1949年1月的降雨量数据(先只涵盖一个月)
print("读取1949年1月降雨量数据...")
dates, rainfall = read_rainfall_data(
    'd:/GitHub/my python project/matplotlib/sitka_weather_2014.csv',
    year=1949,
    month=1
)

print(f"\n共读取 {len(dates)} 天的数据")

if len(dates) > 0:
    print(f"降雨量范围: {min(rainfall):.1f}mm - {max(rainfall):.1f}mm")
    print(f"总降雨量: {sum(rainfall):.1f}mm")

    # 创建图表
    fig, ax = plt.subplots(figsize=(12, 6), dpi=128)

    # 绘制柱状图
    ax.bar(dates, rainfall, color='skyblue', edgecolor='navy', alpha=0.7, width=0.8)

    # 设置标题和标签
    ax.set_title("2014年1月每日降雨量", fontsize=16)
    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel("降雨量 (mm)", fontsize=12)

    # 设置X轴格式
    ax.xaxis.set_major_locator(DayLocator(interval=1))  # 每天显示一个刻度
    ax.xaxis.set_major_formatter(DateFormatter('%m-%d'))
    fig.autofmt_xdate()

    # 添加网格
    ax.grid(True, alpha=0.3, axis='y')

    # 添加统计信息文本
    stats_text = f"总降雨量: {sum(rainfall):.1f}mm\n平均降雨量: {sum(rainfall)/len(rainfall):.1f}mm/天\n最大日降雨量: {max(rainfall):.1f}mm"
    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.show()
else:
    print("没有找到数据，请检查年份和月份设置")