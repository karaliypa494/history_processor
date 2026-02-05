# utils.py

from datetime import datetime, timezone, timedelta

from fixer import ConsistencyFixer
from log_module import log


def get_max_sell(data):
    levels = []
    for i in data:
        levels.append(int(i[2]))
    max_sell_lvl = max(levels)
    return max_sell_lvl


def generate_uids(max_sell_lvl):
    target_lvl = 1
    uids = []
    for _ in range(max_sell_lvl):
        uid = f'o_0+{target_lvl}.1'
        uids.append(uid)
        target_lvl += 1 if target_lvl < 7 else 0       
    return uids


def find_buy_data(data):
    result = None
    for i in data:
        if i[2] == 0 and i[3] > 0:
            price = i[1]
            lvl = i[2]
            qty = i[3]
            val = i[4]
            fee = i[5]
            result = [f'{f'[inserted]':>20}', price, lvl, qty, val, fee]
            break
    return result


def get_templates(data, max_sell_lvl=None):
    if max_sell_lvl is None:
        max_sell_lvl = get_max_sell(data)
    buy_data = find_buy_data(data)
    uids = generate_uids(max_sell_lvl)
    templates = []
    for uid in uids:
        sample = buy_data.copy()
        sample.append(uid)
        templates.append(sample)
    return templates


def build_grid_levels(config):
    start_price = config.start_price
    levels_count = config.levels_count
    precision = 2
    grid_step = 1 + config.grid_step    
    grid = {
        'prices_as_keys': {start_price: 0},
        'idxs_as_keys': {0: start_price}
    }
    for i in range(1, levels_count + 1):
        factor = grid_step ** i # 0.0075 * 2 = 1.0075
        upper_price = round(start_price * factor, precision)
        lower_price = round(start_price / factor, precision)
        grid['prices_as_keys'][upper_price] = i
        grid['idxs_as_keys'][i] = upper_price
        grid['prices_as_keys'][lower_price] = -i
        grid['idxs_as_keys'][-i] = lower_price
    return grid


def prepare_data(values):
    data = {
        'lvl': [],
        'dir': []
    }
    row = 3
    for i in values:
        data['lvl'].append(i[2])
        data['dir'].append(i[3])
        row += 1
    return {'trading_data': data}


def _format_date_and_time(timestamp_ms):
    timestamp_sec = int(timestamp_ms) / 1000
    dt_object = datetime.fromtimestamp(timestamp_sec, tz=timezone.utc)
    # Get componens separately. Needed to work on differnt OS
    day = dt_object.day  # Day with no leading zero (1-31)
    month_abbr = dt_object.strftime('%b')
    year_short = dt_object.strftime('%y')
    time_part = dt_object.strftime('%H:%M:%S')
    formatted_date = f'{day} {month_abbr} \'{year_short} [{time_part}]'
    return formatted_date


def process_data(config, response):
    grid = build_grid_levels(config)
    prices = list(grid['prices_as_keys'].keys())
    values = []
    prev_dt = ''
    for order in response:
        if order['side'] == 'Buy':
            is_buy = True
        else:
            is_buy = None
        f_dnt = _format_date_and_time(order['updatedTime'])
        date_n_time = f_dnt if f_dnt[:10] != prev_dt else f_dnt[10:]
        prev_dt = f_dnt[:10]
        price = round(float(order['avgPrice']), 2)
        idx = grid['prices_as_keys'][price] if price in grid['prices_as_keys'] else None
        if idx is None:
            log.warning(f'Executed price {price} is out of the grid')
            nearest = min(prices, key=lambda p: abs(p - price))
            idx = grid['prices_as_keys'][nearest]   
        qty = float(order['qty']) if is_buy else -float(order['qty'])
        val = -float(order['cumExecValue']) if is_buy else float(order['cumExecValue'])
        fee = -float(order['cumExecFee'])
        row = [f'{date_n_time:>21}', price, idx, qty, val, fee]
        values.append(row)
    checker = ConsistencyFixer(values)
    values = checker.fix_consistency(grid['idxs_as_keys'])
    return values


def convert_into_ms(date):
    date_object = datetime.strptime(date, '%Y-%m-%d')
    timestamp_in_seconds = date_object.timestamp()
    timestamp_in_miliseconds = int(timestamp_in_seconds * 1000)
    return timestamp_in_miliseconds


def get_seven_days_history(session, params):
    all_orders = []
    current_params = params.copy()
    while True:
        response = session.get_order_history(**current_params)
        all_orders.extend(response['result']['list'])
        cursor = response['result'].get('nextPageCursor')
        if not cursor:
            break
        current_params['cursor'] = cursor
    all_orders.reverse()
    return all_orders


def get_filled_limit_orders(session, params):
    all_orders = []
    start_time = params['startTime']
    end_time = params['endTime']
    seven_days_in_ms = 7 * 24 * 60 * 60 * 1000
    current_start = start_time
    while current_start < end_time:
        current_end = min(current_start + seven_days_in_ms, end_time)
        chunk_params = params.copy()
        chunk_params['startTime'] = current_start
        chunk_params['endTime'] = current_end
        if 'cursor' in chunk_params:
            del chunk_params['cursor']
        chunk_orders = get_seven_days_history(session, chunk_params)
        all_orders.extend(chunk_orders)
        current_start = current_end
    # templates = get_templates(all_orders)
    return all_orders