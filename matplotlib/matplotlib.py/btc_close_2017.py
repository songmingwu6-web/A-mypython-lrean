import json 
import pygal 
import math 
import datetime 
import statistics 
from itertools import groupby 
from pathlib import Path 
 
pygal.etree.etree.to_etree()  # 规避 pygal 1.7.0 与 lxml 6.x 的兼容性问题 
 
filename = Path(__file__).resolve().parent.parent / 'tianwei_close_qfq.json' 
OUT_DIR = Path(__file__).resolve().parent 
 
with open(filename, encoding='utf-8') as f: 
     raw_data = json.load(f) 
 
 # 前复权数据已是 date/month/week/weekday/close 格式；兼容旧的不复权数据（字段为 day） 
btc_data = [] 
for item in raw_data: 
     if 'date' in item: 
         btc_data.append(item) 
         continue 
     d = datetime.date.fromisoformat(item['day']) 
     btc_data.append({ 
         'date': item['day'], 
         'month': '{0:02d}'.format(d.month), 
         'week': str(d.isocalendar()[1]), 
         'weekday': d.strftime('%A'), 
         'close': item['close'], 
     }) 
 
dates, close_prices = [], [] 
for btc_dict in btc_data: 
     dates.append(btc_dict['date']) 
     close_prices.append(float(btc_dict['close'])) 
 
 
def draw_line(x_data, y_data, title, y_legend, by_week=False, by_weekday=False, 
               major_step=None, label_map=None, relative=False, y_range=None): 
     xy_map = [] 
     if by_weekday: 
         key_func = lambda _: _[0] 
     elif by_week: 
         key_func = lambda _: '{0}-W{1:02d}'.format(*datetime.date.fromisoformat(_[0]).isocalendar()[:2]) 
     else: 
         key_func = lambda _: _[0][:7] 
     for x, y in groupby(sorted(zip(x_data, y_data)), key=key_func): 
         y_list = [v for _, v in y] 
         xy_map.append([x, sum(y_list) / len(y_list)]) 
     x_unique, y_mean = [*zip(*xy_map)] 
     x_unique = [str(v) for v in x_unique] 
     labels = [label_map[v] for v in x_unique] if label_map else x_unique 
 
     # 分组均值彼此差距很小时，pygal 自动缩放 Y 轴会把微小差异放大成“明显规律”， 
     # 因此改为画相对整体均值的偏离百分比，让真实幅度一目了然 
     if relative: 
         overall = sum(y_data) / len(y_data) 
         y_mean = [(v / overall - 1) * 100 for v in y_mean] 
 
     line_chart = pygal.Line(x_label_rotation=20, show_minor_x_labels=False, width=1000) 
     line_chart.title = title 
     line_chart.x_labels = labels 
     line_chart.x_labels_major = labels[::major_step] if major_step else labels 
     if relative: 
         line_chart.y_title = '相对均值偏离（%）' 
         line_chart.range = (-1, 1) 
     if y_range: 
         line_chart.range = y_range 
     line_chart.add(y_legend, y_mean) 
     line_chart.render_to_file(str(OUT_DIR / (title + '.svg'))) 
     return line_chart 
 
 
 # ---------------- 图一：对数收盘价 + 200 日均线 ---------------- 
 # 对数坐标下指数级上涨呈直线，叠加均线后能看出“跌破均线即长期受压”的规律 
window = 200 
ma200 = [] 
for i in range(len(close_prices)): 
     if i < window - 1: 
         ma200.append(None) 
     else: 
         ma200.append(math.log10(sum(close_prices[i - window + 1:i + 1]) / window)) 
 
line_chart = pygal.Line(x_label_rotation=20, show_minor_x_labels=False, width=1000) 
line_chart.title = '天味食品收盘价对数变换与200日均线（￥）' 
line_chart.x_labels = dates 
N = 120  # 1842 个交易日若每 20 天标一次会挤成一团，改为每 120 天标一次 
line_chart.x_labels_major = dates[::N] 
line_chart.add('log10 收盘价', [math.log10(p) for p in close_prices]) 
line_chart.add('log10 200日均线', ma200) 
line_chart.render_to_file(str(OUT_DIR / '收盘价对数变换折线图.svg')) 
 
 # 最后一个月和最后一周不完整，统计时排除 
last_month = dates[-1][:7] 
idx_month = next(i for i, d in enumerate(dates) if d[:7] == last_month) 
last_week = datetime.date.fromisoformat(dates[-1]).isocalendar()[:2] 
idx_week = next(i for i, d in enumerate(dates) if datetime.date.fromisoformat(d).isocalendar()[:2] == last_week) 
 
 # 月均：约 91 个点，每 6 个标一次；周均：约 390 个点，每 26 个标一次 
line_chart_month = draw_line(dates[:idx_month], close_prices[:idx_month], 
                              '收盘价月日均值（￥）', '月日均值', major_step=6) 
 # 周分组键用 ISO 年+周号（YYYY-Www），只用周号会把不同年份的同一周号合并 
line_chart_week = draw_line(dates[:idx_week], close_prices[:idx_week], 
                             '收盘价周日均值（￥）', '周日均值', by_week=True, major_step=26) 
 
 # ---------------- 图二：星期收益率（而非价格） ---------------- 
 # 价格均值会被长期趋势污染（牛市中任何一天都高于熊市），收益率才是真正的星期效应检验 
daily_returns = [None] + [close_prices[i] / close_prices[i - 1] - 1 for i in range(1, len(close_prices))] 
weekdays_int = [datetime.date.fromisoformat(d).isoweekday() for d in dates[:idx_week]] 
ret_by_wd = {} 
for i, w in enumerate(weekdays_int): 
     if daily_returns[i] is not None: 
         ret_by_wd.setdefault(w, []).append(daily_returns[i]) 
all_ret = [r for r in daily_returns if r is not None] 
ret_mu = sum(all_ret) / len(all_ret) 
ret_sd = statistics.stdev(all_ret) 
 
wd_labels = {1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五'} 
wd_mean, wd_t = [], {} 
for w in sorted(ret_by_wd): 
     v = ret_by_wd[w] 
     m = sum(v) / len(v) 
     wd_mean.append(m * 100) 
     wd_t[w] = (m - ret_mu) / (statistics.stdev(v) / len(v) ** 0.5) 
 
line_chart_weekday = pygal.Line(x_label_rotation=20, show_minor_x_labels=False, width=1000) 
line_chart_weekday.title = '天味食品各星期日均收益率（%）' 
line_chart_weekday.x_labels = [wd_labels[w] for w in sorted(ret_by_wd)] 
line_chart_weekday.x_labels_major = line_chart_weekday.x_labels 
 # 纵轴固定 ±0.5%：日波动约 2.9%，任何超过该量级的差异才有实际意义 
line_chart_weekday.range = (-0.5, 0.5) 
line_chart_weekday.y_title = '日均收益率（%）' 
line_chart_weekday.add('日均收益率', wd_mean) 
line_chart_weekday.render_to_file(str(OUT_DIR / '收盘价星期收益率（%）.svg')) 
 
 # ---------------- 星期效应逐年漂移 ---------------- 
 # 全样本看不出星期效应，但逐年拆开后差异可能被趋势性行情掩盖，需要分年复核 
year_wd_ret = {} 
for i in range(1, idx_week): 
     year_wd_ret.setdefault(dates[i][:4], {}).setdefault(weekdays_int[i], []).append(daily_returns[i]) 
years = sorted(year_wd_ret) 
 
line_chart_year = pygal.Bar(x_label_rotation=0, show_minor_x_labels=False, width=1000) 
line_chart_year.title = '天味食品各年份星期日均收益率对比（%）' 
line_chart_year.x_labels = years 
line_chart_year.x_labels_major = years 
 # 与全样本图保持同一量级，避免自动缩放把 0.1% 的差异画成鸿沟 
line_chart_year.range = (-1.5, 1.5) 
line_chart_year.y_title = '日均收益率（%）' 
for w in range(1, 6): 
     line_chart_year.add(wd_labels[w], 
                         [sum(year_wd_ret[y][w]) / len(year_wd_ret[y][w]) * 100 if w in year_wd_ret[y] else None 
                          for y in years]) 
line_chart_year.render_to_file(str(OUT_DIR / '收盘价星期收益率逐年对比（%）.svg')) 
 
year_report = [] 
max_abs_t = 0.0 
for y in years: 
     g = year_wd_ret[y] 
     year_rets = [r for v in g.values() for r in v] 
     mu_y = sum(year_rets) / len(year_rets) 
     sd_y = statistics.stdev(year_rets) 
     m = {w: sum(v) / len(v) for w, v in g.items()} 
     t = {w: (m[w] - mu_y) / (statistics.stdev(g[w]) / len(g[w]) ** 0.5) for w in g} 
     max_abs_t = max(max_abs_t, max(abs(v) for v in t.values())) 
     rng = max(m.values()) - min(m.values()) 
     strong, weak = max(m, key=m.get), min(m, key=m.get) 
     year_report.append( 
         '{}  {} 个交易日，日波动 {:.2f}%｜极差 {:.2f}%（占波动 {:.1f}%）｜最强 {} {:+.2f}%（t={:+.2f}）｜最弱 {} {:+.2f}%（t={:+.2f}）'.format( 
             y, len(year_rets), sd_y * 100, rng * 100, rng / sd_y * 100, 
             wd_labels[strong], m[strong] * 100, t[strong], 
             wd_labels[weak], m[weak] * 100, t[weak])) 
 
for line in year_report: 
     print(line) 
print('逐年最强星期的 |t| 最大值 {:.2f}，40 次比较的 Bonferroni 阈值约 3.0'.format(max_abs_t)) 
 
 # ---------------- 跨年周影响评估 ---------------- 
weekly = {} 
for d, c in zip(dates, close_prices): 
     y, w, _ = datetime.date.fromisoformat(d).isocalendar() 
     weekly.setdefault((y, w), []).append((d, c)) 
week_keys = sorted(weekly) 
 
week_ret = {} 
for i, k in enumerate(week_keys): 
     prev_close = weekly[week_keys[i - 1]][-1][1] if i else weekly[k][0][1] 
     week_ret[k] = weekly[k][-1][1] / prev_close - 1 
 
week_mu = sum(week_ret.values()) / len(week_ret) 
week_sd = statistics.stdev(week_ret.values()) 
 
 
def monday_of(key): 
     return datetime.date.fromisocalendar(key[0], key[1], 1) 
 
 
cross_keys = [k for k in week_keys 
               if monday_of(k).year != (monday_of(k) + datetime.timedelta(days=6)).year] 
 
full_rets = [week_ret[k] for k in week_keys if len(weekly[k]) == 5] 
part_rets = [week_ret[k] for k in week_keys if len(weekly[k]) < 5] 
 
 # 只用周号分组会把 8 年的同一周号压成一个点，这里量化这种错误的影响 
naive = {} 
for (y, w), v in weekly.items(): 
     naive.setdefault(w, []).append(sum(c for _, c in v) / len(v)) 
collide = sum(1 for w in naive if len(naive[w]) > 1) 
 
report = [] 
report.append('周收益率：均值 {:+.2f}%，标准差 {:.2f}%，样本 {} 周'.format( 
     week_mu * 100, week_sd * 100, len(week_ret))) 
report.append('完整周（5 个交易日）{} 周，周收益标准差 {:.2f}%'.format( 
     len(full_rets), statistics.stdev(full_rets) * 100)) 
report.append('不完整周（含节假日/上市首周）{} 周，周收益标准差 {:.2f}%'.format( 
     len(part_rets), statistics.stdev(part_rets) * 100)) 
report.append('跨年周 {} 个，占全部 {:.1f}%'.format(len(cross_keys), len(cross_keys) / len(week_keys) * 100)) 
for k in cross_keys: 
     r = week_ret[k] 
     report.append('  {}-W{:02d} 周一起 {}，{} 个交易日，周收益 {:+.2f}%，z={:+.2f}'.format( 
         k[0], k[1], monday_of(k), len(weekly[k]), r * 100, (r - week_mu) / week_sd)) 
report.append('跨年周平均 |z| = {:.2f}，全样本 |z|>2 的周有 {} 个'.format( 
     sum(abs((week_ret[k] - week_mu) / week_sd) for k in cross_keys) / len(cross_keys), 
     sum(1 for r in week_ret.values() if abs((r - week_mu) / week_sd) > 2))) 
report.append('若只用周号分组：{} 个周号中 {} 个会跨年合并，周均图会从 {} 个点塌缩为 {} 个点'.format( 
     len(naive), collide, len(weekly), len(naive))) 
 
for line in report: 
     print(line) 
 
with open(OUT_DIR / '收盘价Dashboard.html', 'w', encoding='utf-8') as html_file: 
     html_file.write('<html><head><title>天味食品收盘价Dashboard</title><meta charset="utf-8"></head><body>\n') 
     for svg in ['收盘价对数变换折线图.svg', '收盘价月日均值（￥）.svg', 
                 '收盘价周日均值（￥）.svg', '收盘价星期收益率（%）.svg', 
                 '收盘价星期收益率逐年对比（%）.svg']: 
         html_file.write('<object type="image/svg+xml" data="{0}" height=500></object>\n'.format(svg)) 
     for heading, block in [('星期效应逐年漂移', year_report), ('跨年周影响评估', report)]: 
         html_file.write('<h2>{0}</h2>\n<pre>\n'.format(heading)) 
         for line in block: 
             html_file.write(line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + '\n') 
         html_file.write('</pre>\n') 
     html_file.write('</body></html>\n') 
 
print('数据条数', len(dates), dates[0], '~', dates[-1]) 
print('月均点', idx_month, '周均点', idx_week)