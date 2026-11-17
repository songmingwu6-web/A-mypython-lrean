import json
import pygal
import math
import datetime
from itertools import groupby
pygal.etree.etree.to_etree() #规避pygal1.1.0与pygal1.2.0的兼容性
#将数据加载到一个列表中
filename = 'btc_close_2017.json'
with open(filename)as f:
    btc_data = json.load(f)
    
#收集所有数据
dates,close_prices = [], []


#打印每一天的信息
for btc_dict in btc_data:
    date = btc_dict['date']
    
    dates.append(date)
    close_prices.append(int(float(btc_dict['close'])))
def draw_line(x_data,y_data,title,y_legend,by_week=False,by_weekday=False):
    xy_map =[]
    if by_weekday:
        key_func = lambda _: _[0]
    elif by_week:
        key_func = lambda _: datetime.date.fromisoformat(_[0]).isocalendar()[1]
    else:
        key_func = lambda _: _[0][:7]
    for x,y in groupby(sorted(zip(x_data,y_data)),key=key_func):
        y_list = [v for _,v in y]
        xy_map.append([x,sum(y_list)/len(y_list)])
    x_unique,y_mean=[*zip(*xy_map)]
    x_unique = [str(v) for v in x_unique]

    line_chart =pygal.Line(x_label_rotation=20)
    line_chart.title= title
    line_chart.x_labels = x_unique
    line_chart.add(y_legend,y_mean)
    line_chart.render_to_file(title+'.svg')
    return line_chart

line_chart = pygal.Line(x_label_rotation=20, show_minor_x_labels=False)
line_chart.title = '收盘价对数变换（￥）'
line_chart.x_labels = dates
N = 20  # x轴坐标每隔20天显示一次
line_chart.x_labels_major = dates[::N]
close_prices_log = [math.log10(price)for price in close_prices]
line_chart.add('log收盘价', close_prices_log)
line_chart.render_to_file('收盘价对数变换折线图.svg')
idx_month = dates.index('2017-12-01')
line_chart_month = draw_line(dates[:idx_month], close_prices[:idx_month], '收盘价月日均值（￥）', '月日均值')
line_chart_month
idx_week = dates.index('2017-12-11')
line_chart_week = draw_line(dates[1:idx_week], close_prices[1:idx_week], '收盘价周日均值（￥）', '周日均值', by_week=True)
line_chart_week
idx_week = dates.index('2017-12-11')
wd = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
weekdays_int = [datetime.date.fromisoformat(d).isoweekday() for d in dates[1:idx_week]]
line_chart_weekday = draw_line(weekdays_int, close_prices[1:idx_week],'收盘价星期均值（￥）','星期均值',by_weekday = True)
line_chart_weekday.x_labels = ['周一','周二','周三','周四','周五','周六','周日']
line_chart_weekday.render_to_file('收盘价星期均值折线图.svg')
with open('收盘价Dashboard.html', 'w', encoding = 'utf-8')as html_file:
    html_file.write('<html><head><title>收盘价Dashboard</title><meta charset= "utf-8"></head><body>\n')
    for svg in ['收盘价对数变换折线图.svg','收盘价月日均值（￥）.svg','收盘价周日均值（￥）.svg','收盘价星期均值折线图.svg']:
        html_file.write('<object type="image/svg+xml" data="{0}" height=500></object>\n'.format(svg))

    html_file.write('</body></html>\n')