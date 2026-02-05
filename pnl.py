# pnl.py

from log_module import log


def _get_total_val_formula(start_row, current_row):
    base_gain = f'sum(I${start_row}:I{current_row})'
    quote_gain = f'sum(J${start_row}:J{current_row})'
    price = f'B{current_row}'
    return f'={base_gain}*{price}+{quote_gain}'


def _get_quote_gain_formula(buy_row, sell_row):
    buy = f'E{buy_row}'
    sell = f'E{sell_row}'
    fee = f'F{sell_row}'
    return f'={buy}+{sell}+{fee}'


def _get_base_gain_formula(buy_row, sell_row):
    buy = f'D{buy_row}'
    sell = f'D{sell_row}'
    fee = f'F{buy_row}'
    return f'={buy}+{sell}+{fee}'


def _get_trades_count_formula(start_row, current_row):
    trades_count_formula = f'="Trade " & COUNTIF(D${start_row}:D{current_row}, "<0")'
    return trades_count_formula


def _get_formulas(start_row, buy_row, sell_row):
    return [
        _get_trades_count_formula(start_row, sell_row),
        _get_base_gain_formula(buy_row, sell_row),
        _get_quote_gain_formula(buy_row, sell_row),
        _get_total_val_formula(start_row, sell_row)
    ]


def _process_trades(data, start_row):
    uids_to_rows = {}
    row = 3
    for i in data:
        uid = i[6]
        c_uid = uid if uid.startswith('c') else None
        if not c_uid:
            o_uid = uid
            uids_to_rows[o_uid] = row
            i.extend([''] * 4)
            row += 1
            continue
        o_uid = f'o{c_uid[1:]}'
        buy_row = uids_to_rows[o_uid] if o_uid in uids_to_rows else None 
        formulas = _get_formulas(start_row, buy_row, row)
        i.extend(formulas)
        row += 1
    return data


def calculate_pnl(data, start_row=3):
    results = _process_trades(data, start_row)
    return results
