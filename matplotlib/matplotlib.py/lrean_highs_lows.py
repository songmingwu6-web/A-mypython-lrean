import csv
from datetime import datetime
from matplotlib import pyplot as plt
from matplotlib.dates import YearLocator, MonthLocator, DateFormatter
from matplotlib.ticker import MultipleLocator
# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # Windows 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号
#从文件中获取最高气温和最低气温
filename = 'sitka_weather_1994-2026.csv'
with open(filename)as f:
    reader = csv.reader(f)
    header_row = next(reader)
    dates,highs,lows =[],[],[]
    for row in reader:
        try:
            #日期在第2列（索引1），格式为 "1994-01"
            current_date = datetime.strptime(row[1],'%Y-%m')
            # 只保留1994-2026年的数据
            if current_date.year not in range(1994, 2027):
                continue
            # 检查温度数据是否为空
            if not row[72].strip() or not row[74].strip():
                continue
            highs.append(float(row[72].strip()))
            lows.append(float(row[74].strip()))
            dates.append(current_date)
          
        except ValueError:
            print(row, '数据格式错误')
#根据数据绘制图形
fig = plt.figure(dpi = 128,figsize = (10,6))
plt.plot(dates,highs,c='red',alpha = 0.5)
plt.plot(dates,lows,c = 'blue',alpha=0.5)
plt.fill_between(dates,highs,lows,facecolor='blue',alpha=0.8)
#设置图形格式
plt.title("1994-2026年每月最高温与最低温",fontsize=24)
plt.xlabel('',fontsize=8)
fig.autofmt_xdate()
plt.ylabel("Temperature(c)",fontsize=8)
# 设置X轴年份刻度，每1年显示一次
plt.gca().xaxis.set_major_locator(YearLocator(1))
plt.gca().xaxis.set_major_formatter(DateFormatter('%Y'))
# 设置Y轴温度刻度，每2度显示一次
plt.gca().yaxis.set_major_locator(MultipleLocator(2))
plt.tick_params(axis='both',which='major',labelsize=8)
plt.show()