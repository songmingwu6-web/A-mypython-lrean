import csv
from datetime import datetime
from matplotlib import pyplot as plt
#从文件中获取日期和最高气温
filename = 'sitka_weather_2014.csv'
with open(filename)as f:
    reader = csv.reader(f)
    header_row = next(reader)
    dates,highs,lows=[], [],[]
    for row in reader:
        try:
            # 日期在第2列（索引1），格式为 "2014-01-01"
            current_date = datetime.strptime(row[1],"%Y-%m-%d")
            # 只提取1949年的数据
            if current_date.year != 1949:
                continue
            # 每日最高气温在第13列（索引12），单位是摄氏度×10，需要去除空格
            high = int(row[12].strip()) / 10
            # 每日最低气温在第14列（索引13），单位是摄氏度×10，需要去除空格
            low = int(row[14].strip()) / 10
            dates.append(current_date)
            highs.append(high)
            lows.append(low)
        except ValueError:
            print(f"跳过无效数据： {row}")
    #根据数据绘制图形
    fig = plt.figure(dpi=128,figsize=(10,6))
    plt.plot(dates,highs,c='red',alpha=0.5)
    plt.plot(dates,lows,c='blue',alpha=0.5)
    plt.fill_between(dates,highs,lows,facecolor='blue',alpha=0.1)
    #设置图形格式
    plt.title('Daily high temperatures - 1949',fontsize=24)
    plt.xlabel('',fontsize=8)
    fig.autofmt_xdate()
    plt.ylabel("Temperature(C)",fontsize=8)
    plt.tick_params(axis='both',which='major',labelsize=8)
    plt.show()