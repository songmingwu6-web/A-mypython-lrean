import csv
from datetime import datetime
from matplotlib import pyplot as plt
from matplotlib.dates import YearLocator, MonthLocator, DateFormatter
from matplotlib.ticker import MultipleLocator

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def read_weather_data(filename, year_filter=None):
    """读取天气数据文件，返回日期、最高温、最低温列表"""
    dates, highs, lows = [], [], []
    with open(filename) as f:
        reader = csv.reader(f)
        header_row = next(reader)
        print(f"\n{filename} 的列名:")
        for index, column_header in enumerate(header_row):
            print(index, column_header)
        
        for row in reader:
            try:
                current_date = datetime.strptime(row[1], '%Y-%m')
                
                # 年份过滤
                if year_filter and current_date.year not in year_filter:
                    continue
                
                # 根据列索引获取温度数据
                # sitka数据: TMAX在第73列(索引72), TMIN在第75列(索引74)
                # death_valley数据: TMAX在第3列(索引2), TMIN在第4列(索引3)
                if len(row) > 74:  # sitka格式
                    high = float(row[72].strip())
                    low = float(row[74].strip())
                else:  # death_valley格式
                    high = float(row[2].strip())
                    low = float(row[3].strip())
                
                dates.append(current_date)
                highs.append(high)
                lows.append(low)
            except ValueError:
                print(row, '数据格式错误')
    
    return dates, highs, lows

# 读取锡特卡数据（只取2014年以便与死亡谷比较）
print("读取锡特卡数据...")
sitka_dates, sitka_highs, sitka_lows = read_weather_data(
    'd:/GitHub/my python project/matplotlib/sitka_weather_1994-2026.csv', 
    year_filter=range(2014, 2015)
)

# 读取死亡谷数据
print("\n读取死亡谷数据...")
death_dates, death_highs, death_lows = read_weather_data('d:/GitHub/my python project/matplotlib/matplotlib.py/death_valley_2014.csv')

# 计算统一的y轴范围
all_temps = sitka_highs + sitka_lows + death_highs + death_lows
y_min = min(all_temps) - 5  # 留一些余量
y_max = max(all_temps) + 5

print(f"\n温度范围: {y_min:.1f}°C 到 {y_max:.1f}°C")
print(f"锡特卡: {min(sitka_lows):.1f}°C - {max(sitka_highs):.1f}°C")
print(f"死亡谷: {min(death_lows):.1f}°C - {max(death_highs):.1f}°C")

# 创建两个子图，使用相同的y轴刻度
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10), dpi=128, sharex=True)

# 图1: 锡特卡气温
ax1.plot(sitka_dates, sitka_highs, c='red', alpha=0.5, label='最高温')
ax1.plot(sitka_dates, sitka_lows, c='blue', alpha=0.5, label='最低温')
ax1.fill_between(sitka_dates, sitka_highs, sitka_lows, facecolor='blue', alpha=0.1)
ax1.set_title("2014年锡特卡气温", fontsize=16)
ax1.set_ylabel("温度 (°C)", fontsize=12)
ax1.set_ylim(y_min, y_max)  # 设置统一的y轴范围
ax1.legend()
ax1.grid(True, alpha=0.3)

# 图2: 死亡谷气温
ax2.plot(death_dates, death_highs, c='red', alpha=0.5, label='最高温')
ax2.plot(death_dates, death_lows, c='blue', alpha=0.5, label='最低温')
ax2.fill_between(death_dates, death_highs, death_lows, facecolor='blue', alpha=0.1)
ax2.set_title("2014年死亡谷气温", fontsize=16)
ax2.set_xlabel('日期', fontsize=12)
ax2.set_ylabel("温度 (°C)", fontsize=12)
ax2.set_ylim(y_min, y_max)  # 设置统一的y轴范围
ax2.legend()
ax2.grid(True, alpha=0.3)

# 设置X轴格式
for ax in [ax1, ax2]:
    ax.xaxis.set_major_locator(MonthLocator())
    ax.xaxis.set_major_formatter(DateFormatter('%Y-%m'))
    ax.tick_params(axis='both', which='major', labelsize=10)

fig.autofmt_xdate()
plt.tight_layout()
plt.show()

# 另外创建一个对比图：在一个图表中显示两地最高温
fig2, ax = plt.subplots(figsize=(10, 6), dpi=128)
ax.plot(sitka_dates, sitka_highs, c='blue', alpha=0.7, label='锡特卡最高温', linewidth=2)
ax.plot(death_dates, death_highs, c='red', alpha=0.7, label='死亡谷最高温', linewidth=2)
ax.fill_between(sitka_dates, sitka_highs, death_highs, 
                where=[h1 > h2 for h1, h2 in zip(sitka_highs, death_highs)],
                facecolor='blue', alpha=0.1)
ax.fill_between(death_dates, sitka_highs, death_highs, 
                where=[h2 > h1 for h1, h2 in zip(sitka_highs, death_highs)],
                facecolor='red', alpha=0.1)

ax.set_title("2014年锡特卡 vs 死亡谷 最高温对比", fontsize=16)
ax.set_xlabel('日期', fontsize=12)
ax.set_ylabel("温度 (°C)", fontsize=12)
ax.legend(fontsize=12)
ax.grid(True, alpha=0.3)
ax.xaxis.set_major_locator(MonthLocator())
ax.xaxis.set_major_formatter(DateFormatter('%Y-%m'))
fig2.autofmt_xdate()
plt.tight_layout()
plt.show()