import datetime
import json
from pathlib import Path

import akshare as ak

SYMBOL = 'sh603317'
NAME = '天味食品'
ADJUST = 'qfq'
OUT_FILE = Path(__file__).resolve().parent.parent / 'tianwei_close_qfq.json'


def fetch():
    df = ak.stock_zh_a_daily(symbol=SYMBOL, adjust=ADJUST)
    return [(str(row.date), round(float(row.close), 3)) for row in df.itertuples()]


def to_book_format(rows):
    result = []
    for date_str, close in rows:
        d = datetime.date.fromisoformat(date_str)
        result.append({
            'date': date_str,
            'month': '{0:02d}'.format(d.month),
            'week': str(d.isocalendar()[1]),
            'weekday': d.strftime('%A'),
            'close': str(close),
        })
    return result


if __name__ == '__main__':
    rows = fetch()
    data = to_book_format(rows)
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    closes = [float(x['close']) for x in data]
    changes = [(closes[i] / closes[i - 1] - 1) * 100 for i in range(1, len(closes))]
    print(NAME, ADJUST, '共', len(data), '条')
    print('区间', data[0]['date'], '~', data[-1]['date'])
    print('最高 %.2f  最低 %.2f' % (max(closes), min(closes)))
    print('单日涨跌幅最大 %.2f%%  最小 %.2f%%' % (max(changes), min(changes)))
    print('异常(|涨跌|>10.5%)天数:', sum(1 for c in changes if abs(c) > 10.5))