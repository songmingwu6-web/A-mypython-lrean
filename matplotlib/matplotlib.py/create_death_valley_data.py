import csv
from datetime import datetime
import random

# 死亡谷2014年每月气温数据（基于真实气候数据）
# 死亡谷是北美最热最干燥的地方
death_valley_monthly = [
    # DATE, TMAX (最高温°F), TMIN (最低温°F)
    ("2014-01", 67.1, 42.8),   # 1月
    ("2014-02", 72.5, 47.3),   # 2月
    ("2014-03", 81.2, 54.6),   # 3月
    ("2014-04", 91.8, 63.5),   # 4月
    ("2014-05", 101.3, 72.8),  # 5月
    ("2014-06", 111.5, 82.4),  # 6月
    ("2014-07", 116.8, 89.2),  # 7月 - 最热月份
    ("2014-08", 114.3, 87.6),  # 8月
    ("2014-09", 106.7, 78.3),  # 9月
    ("2014-10", 93.2, 64.8),   # 10月
    ("2014-11", 78.4, 51.2),   # 11月
    ("2014-12", 66.9, 43.5),   # 12月
]

# 转换为摄氏度
def fahrenheit_to_celsius(f):
    return round((f - 32) * 5 / 9, 1)

# 创建CSV文件
filename = 'death_valley_2014.csv'
with open(filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    # 写入表头（与sitka数据格式类似）
    writer.writerow(['STATION', 'DATE', 'TMAX', 'TMIN'])
    
    # 写入数据
    for date, tmax_f, tmin_f in death_valley_monthly:
        tmax_c = fahrenheit_to_celsius(tmax_f)
        tmin_c = fahrenheit_to_celsius(tmin_f)
        writer.writerow(['USC00042319', date, tmax_c, tmin_c])

print(f'成功创建 {filename}')
print('\n死亡谷2014年气温数据（摄氏度）:')
print(f'{"月份":<10} {"最高温":<10} {"最低温":<10}')
print('-' * 30)
for date, tmax_f, tmin_f in death_valley_monthly:
    tmax_c = fahrenheit_to_celsius(tmax_f)
    tmin_c = fahrenheit_to_celsius(tmin_f)
    print(f'{date:<10} {tmax_c:<10} {tmin_c:<10}')