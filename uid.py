# uid.py

from log_module import log

MONITOR = []

def _format_levels(levels):
    formatted_levels = []
    for i in levels:
        if i != 0:
            var = f'+{i}' if i > 0 else f'{i}'
            formatted_levels.append(var)
        else:
            var = '_0'
            formatted_levels.append(var)
    return formatted_levels


def _first_sell_above_1(t, lvl):
    levels = [0, lvl] 
    formatted_levels = _format_levels(levels)
    segment = ''.join(formatted_levels)
    return segment


def _regular_trade(uid_type, lvl):
    if uid_type == 'o':
        levels = [lvl, lvl + 1]
    else:
        levels = [lvl - 1, lvl] 
    formatted_levels = _format_levels(levels)
    segment = ''.join(formatted_levels)
    return segment


def _get_segment(uid_type, lvl):
    # if first_sell above level +1
    if uid_type == 'c' and lvl > 1 and lvl not in MONITOR:
        segment = _first_sell_above_1(uid_type, lvl)
        MONITOR.append(lvl)
    else:
        segment = _regular_trade(uid_type, lvl)
    return segment


def _get_instance(uid_bodies):
    uids = []
    instance = {}
    for body in uid_bodies:
        if not body in instance:
            instance[body] = 1
        else:
            instance[body] += 1
        uid = f'{body}.{instance[body]}'
        uids.append(uid)
        #log.debug(instance)

    return uids


def _get_uid_body(uid_type, lvl):
    try:
        segment = _get_segment(uid_type, int(lvl))
        uid_body = f'{uid_type}{segment}'
        return uid_body
    except ValueError:
        return 'error'


def assign_uids(data):
    info = {
        'uids': [],
        'template': None,
        'max_sell': None
    }
    uid_bodies = []
    try:
        DATE, PRICE, LEVEL, QTY, VALUE, FEE = range(6)
        for row in data:
            lvl = row[LEVEL]
            qty = row[QTY]
            uid_type = 'o' if qty > 0 else 'c'
            uid_body = _get_uid_body(uid_type, lvl)
            uid_bodies.append(uid_body)
            if info['template'] is None and lvl == 0 and qty > 0:
                info['template'] = row
            if info['max_sell'] is None:
                info['max_sell'] = lvl
            if lvl > info['max_sell']:
                info['max_sell'] = lvl

        info['uids'] = _get_instance(uid_bodies)

        return info['uids']
    except Exception:
        dataf = {
            'lvl': [],
            'dir': []
        }
        for a, b, c, d, e, f in data:
            dataf['lvl'].append(c)
            dataf['dir'].append(d)
        for lvl, qty in zip(dataf['lvl'], dataf['dir']):
            uid_type = 'o' if float(qty) > 0 else 'c'
            uid_body = _get_uid_body(uid_type, lvl)
            uid_bodies.append(uid_body)

        uids = _get_instance(uid_bodies)

        return uids
            

# def assign_rows(data, start_row):
#     max_length = max(len(data['lvl']), len(data['qty']), len(data['val']), len(data['fee']), len(data['uid']))
#     end_row = start_row + max_length
#     new['row'] = list(range(start_row, end_row))
#     return new